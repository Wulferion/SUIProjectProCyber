import urllib3
import time
import requests
import logger
import json
import os
from itertools import count
from urllib.parse import urlsplit

from models import *


_trace_request_ids = count(1)


class TokenExpiredException(Exception):
    """
    Custom exception to indicate that the token has expired.
    """
    pass
class TokenInvalidException(Exception):
    """
    Custom exception to indicate that the token is invalid.
    """
    pass
class UnableToLoginException(Exception):
    """
    Custom exception to indicate that the login attempt was unsuccessful.
    """
    pass


class VeeamAPI():

    def __init__(self, base_url):
        
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        logger.init_logger("VeeamApiCaller", level="DEBUG", file_name="veeam_api_caller.log")
        self.base_url = base_url
        self.headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "x-api-version": "1.2-rev0"
        }
        self.access_token = None
        self.refresh_token = None
        self.token_valid = False
        self.refresh_time = time.time()

    def login(self, username, password):
        """
        Authenticate with the Veeam API and obtain access and refresh tokens.
        """
        payload = {
            "username": f"srv-veeambr\\{username}",
            "password": f"{password}",
            "grant_type": "password",
        }
        url = f"{self.base_url}/oauth2/token"

        try:
            response = requests.post(url, headers=self.headers, data=payload, verify=False)
            response.raise_for_status()
            data = response.json()
            self.access_token = data.get("access_token")
            self.refresh_token = data.get("refresh_token")
            self.token_valid = True
            self.refresh_time = time.time() + data.get("expires_in")
            return True
        except requests.exceptions.RequestException as e:
            logger.log(f"Login request failed: {e}", level="error", name="VeeamApiCaller")
            self.token_valid = False
            self.access_token = None
            self.refresh_token = None
            raise UnableToLoginException("Unable to login. Please check your credentials.")

    def refresh_token_call(self):
        """
        Refresh the access token using the refresh token.
        """
        if not self.refresh_token:
            logger.log("No refresh token available. Please login again.", level="error", name="VeeamApiCaller")
            return

        payload = {
            "grant_type": "refresh_token",
            "refresh_token": self.refresh_token
        }
        url = f"{self.base_url}/oauth2/token"

        try:
            response = self._request("POST", url, headers=self.headers, data=payload, verify=False)
            response.raise_for_status()
            data = response.json()
            self.access_token = data.get("access_token")
            self.refresh_token = data.get("refresh_token")
            self.token_valid = True
            self.refresh_time = time.time() + data.get("expires_in")  
        except requests.exceptions.RequestException as e:
            logger.log(f"Token refresh request failed: {e}", level="error", name="VeeamApiCaller")
            self.token_valid = False
            if self.refresh_time < time.time():
                logger.log("Token has expired. Please login again.", level="error", name="VeeamApiCaller")
                raise TokenExpiredException("Token has expired. Please login again.")
            else:
                logger.log("Token refresh failed. Please check your credentials.", level="error", name="VeeamApiCaller")
                raise TokenInvalidException("Token refresh failed. Please check your credentials.")
    
    def check_token(self):
        """
        Check if the token is still valid.
        """
        if self.token_valid and time.time() < self.refresh_time:
            return True
        else:
            self.token_valid = False
            return False
        
    def refresh_token_if_needed(self):
        """
        Refresh the token if it is about to expire.
        """
        if not self.refresh_token:
            return
        if not self.check_token():
            self.refresh_token_call()

    def _request(self, method, url, **kwargs):
        send = requests.get if method == "GET" else requests.post
        call_id = logger.trace_call_id.get()
        if call_id is None:
            return send(url, **kwargs)

        request_id = next(_trace_request_ids)
        started = time.perf_counter()
        response = None
        try:
            response = send(url, **kwargs)
            return response
        except requests.exceptions.RequestException as exc:
            response = exc.response
            raise
        finally:
            params = {"params": kwargs["params"]} if kwargs.get("params") is not None else {}
            logger.write_trace(
                "connector", "http_request", request_id=request_id, call_id=call_id,
                method=method, path=urlsplit(url).path,
                status=response.status_code if response is not None else None,
                duration_ms=round((time.perf_counter() - started) * 1000), **params,
            )

    def _get(self, endpoint, params=None):
        """
        Make a GET request to the Veeam API.
        """
        self.refresh_token_if_needed()
        if not self.token_valid:
            logger.log("Token is not valid. Please login again.", level="error", name="VeeamApiCaller")
            return None

        url = f"{self.base_url}{endpoint}"
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            **self.headers
        }

        response = None
        try:
            response = self._request("GET", url, headers=headers, params=params, verify=False)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.log(f"GET request failed: {e}", level="error", name="VeeamApiCaller")
            if response is not None:
                logger.log(f"Response content: {response.content}", level="debug", name="VeeamApiCaller")
            return None
        
    def _post(self, endpoint, data=None):
        """
        Make a POST request to the Veeam API.
        """
        self.refresh_token_if_needed()
        if not self.token_valid:
            logger.log("Token is not valid. Please login again.", level="error", name="VeeamApiCaller")
            return None

        url = f"{self.base_url}{endpoint}"
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            **self.headers
        }

        try:
            response = self._request("POST", url, headers=headers, json=data, verify=False)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.log(f"POST request failed: {e}", level="error", name="VeeamApiCaller")
            return None


    def _get_paginated(self, endpoint, params=None):
        filters = params or {}
        items = []
        while True:
            skip = len(items)
            response = self._get(endpoint, params={**filters, "skip": skip})
            if response is None:
                raise RuntimeError(f"Unable to retrieve {endpoint} at offset {skip}.")

            page = response["data"]
            pagination = response["pagination"]
            items.extend(page)
            if len(items) >= pagination["total"]:
                if skip == 0:
                    return response
                merged_pagination = {**pagination, "skip": 0, "count": len(items)}
                merged_pagination.pop("limit", None)
                return {"data": items, "pagination": merged_pagination}
            if not page:
                raise RuntimeError(f"Missing results from {endpoint} at offset {skip}.")

    def get_backup_objects(self) -> list[BackupObject]:
        """
        Retrieve the list of backup objects from the Veeam API.
        """
        return [
            BackupObject(
                id=item["id"],
                name=item["name"],
                backup_id=item.get("backupId"),
                platform=item["platformName"],
                restore_points_count=item.get("restorePointsCount"),
                last_run_failed=item.get("lastRunFailed"),
                size_bytes=item.get("size"),
                inventory_id=item.get("objectId"),
                path=item.get("path"),
            )
            for item in self._get_paginated("/v1/backupObjects")["data"]
        ]


    def get_backup(self, backup_id: str) -> Backup:
        """
        Retrieve the details of a specific backup from the Veeam API.
        """
        item = self._get(f"/v1/backups/{backup_id}")
        if item is None:
            raise RuntimeError(f"Unable to retrieve backup {backup_id}.")
        return Backup(
            id=item["id"],
            name=item["name"],
            job_id=item.get("jobId"),
            job_type=item.get("jobType"),
            repository_id=item["repositoryId"],
            repository_name=item.get("repositoryName"),
            creation_time=item["creationTime"],
        )

    def get_restore_points(self, backup_id: str) -> list[RestorePoint]:
        """
        Retrieve the list of restore points for a specific backup from the Veeam API.
        """
        response = self._get_paginated("/v1/restorePoints", params={"backupIdFilter": backup_id})
        return self._map_restore_points(response["data"])

    def get_backup_object_restore_points(self, backup_object_id: str) -> list[RestorePoint]:
        """Retrieve restore points by BackupObject.id, not by backup or inventory ID."""
        response = self._get_paginated(f"/v1/backupObjects/{backup_object_id}/restorePoints")
        return self._map_restore_points(response["data"])

    @staticmethod
    def _map_restore_points(items: list[dict]) -> list[RestorePoint]:
        return [
            RestorePoint(
                id=item["id"],
                backup_id=item["backupId"],
                name=item["name"],
                creation_time=item["creationTime"],
                type=item.get("type"),
                malware_status=item.get("malwareStatus"),
                backup_file_id=item.get("backupFileId"),
                allowed_operations=item.get("allowedOperations"),
            )
            for item in items
        ]

    def get_job(self, job_id: str) -> BackupJob:
        """
        Retrieve the details of a specific job from the Veeam API.
        """
        item = self._get(f"/v1/jobs/{job_id}")
        if item is None:
            raise RuntimeError(f"Unable to retrieve job {job_id}.")
        job_type = item["type"]
        storage_key = "target" if job_type == "BackupCopy" else "storage"
        storage = item.get(storage_key) or {}
        disabled = item.get("isDisabled")
        return BackupJob(
            id=item["id"],
            name=item["name"],
            type=job_type,
            enabled=None if disabled is None else not disabled,
            schedule=item.get("schedule"),
            retention_policy=storage.get("retentionPolicy"),
            gfs_policy=storage.get("gfsPolicy"),
            repository_id=storage.get("backupRepositoryId"),
            virtual_machines=item.get("virtualMachines"),
            source_objects=item.get("sourceObjects"),
        )

    def get_jobs_states(self) -> dict:
        """
        Retrieve the states of all jobs from the Veeam API.
        """
        return self._get_paginated("/v1/jobs/states")

    def get_sessions(
        self,
        *,
        workload_name: str | None = None,
        task_type: str | None = None,
        created_after: datetime | None = None,
        created_before: datetime | None = None,
    ) -> list[BackupSession]:
        """
        Retrieve task sessions with optional server-side filters and timezone-aware date bounds.
        """
        params = {}
        if workload_name is not None:
            params["nameFilter"] = workload_name
        if task_type is not None:
            params["typeFilter"] = task_type
        for key, bound in (
            ("createdAfterFilter", created_after),
            ("createdBeforeFilter", created_before),
        ):
            if bound is not None:
                if bound.utcoffset() is None:
                    raise ValueError(f"{key} requires a timezone-aware datetime.")
                params[key] = bound.isoformat()

        sessions = []
        for item in self._get_paginated("/v1/taskSessions", params=params)["data"]:
            result = item.get("result") or {}
            progress = item.get("progress") or {}
            sessions.append(BackupSession(
                id=item["id"],
                session_id=item["sessionId"],
                name=item["name"],
                state=item.get("state", item.get("scanState")),
                result=result.get("result", item.get("scanResult")),
                message=result.get("message"),
                start_time=item["creationTime"],
                end_time=item.get("endTime"),
                restore_point_id=item.get("restorePointId", item.get("replicaPointId")),
                transferred_bytes=progress.get("transferredSize"),
            ))
        return sessions

    def get_parent_session(self, session_id: str) -> dict:
        """Retrieve the parent session by BackupSession.session_id for job attribution."""
        session = self._get(f"/v1/sessions/{session_id}")
        if session is None:
            raise RuntimeError(f"Unable to retrieve parent session {session_id}.")
        return session

    def get_repositories(self) -> list[Repository]:
        """
        Retrieve the list of repositories from the Veeam API.
        """
        return [
            Repository(
                id=item["id"],
                name=item["name"],
                type=item["type"],
                capacity_gb=item.get("capacityGB"),
                free_gb=item.get("freeGB"),
                used_gb=item.get("usedSpaceGB"),
                online=item.get("isOnline"),
                out_of_date=item.get("isOutOfDate"),
            )
            for item in self._get_paginated("/v1/backupInfrastructure/repositories/states")["data"]
        ]
