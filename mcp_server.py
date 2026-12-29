import os
import time
from uuid import uuid4

from fastmcp import Context, FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.server.lifespan import lifespan
from fastmcp.server.middleware import Middleware
from pydantic import AwareDatetime

import logger
from connector import VeeamAPI
from models import BackupJob, BackupObject


@lifespan
async def veeam_lifespan(_server: FastMCP):
    required = ("VEEAM_API_URL", "VEEAM_USERNAME", "VEEAM_PASSWORD")
    missing = [key for key in required if not os.environ.get(key)]
    if missing:
        raise RuntimeError(f"Missing environment variables: {', '.join(missing)}")

    base_url = os.environ["VEEAM_API_URL"].rstrip("/")
    if not base_url.endswith("/api"):
        raise RuntimeError("VEEAM_API_URL must end in /api.")

    api = VeeamAPI(base_url)
    api.login(os.environ["VEEAM_USERNAME"], os.environ["VEEAM_PASSWORD"])
    yield {"veeam_api": api}


class TraceMiddleware(Middleware):
    async def on_call_tool(self, context, call_next):
        call_id = uuid4().hex
        logger.write_trace(
            "mcp", "tool_call", call_id=call_id,
            tool=context.message.name, arguments=context.message.arguments or {},
        )
        token = logger.trace_call_id.set(call_id)
        started = time.perf_counter()
        outcome = {"success": False}
        try:
            result = await call_next(context)
            evidence = result.structured_content
            if evidence is None:
                evidence = [item.model_dump(mode="json") for item in result.content]
            outcome = {"success": True, "result": evidence}
            return result
        except Exception as exc:
            outcome["error"] = type(exc).__name__
            raise
        finally:
            logger.trace_call_id.reset(token)
            logger.write_trace(
                "mcp", "tool_result", call_id=call_id,
                duration_ms=round((time.perf_counter() - started) * 1000), **outcome,
            )


mcp = FastMCP("VeeamMCP", lifespan=veeam_lifespan, middleware=[TraceMiddleware()])


@mcp.tool
def search_workloads(name: str, ctx: Context) -> list[dict[str, str | None]]:
    """Find workloads by name or name fragment, ignoring case."""
    api: VeeamAPI = ctx.lifespan_context["veeam_api"]
    try:
        workloads = api.get_backup_objects()
    except Exception as exc:
        raise ToolError("Unable to retrieve backup objects from Veeam.") from exc

    query = name.casefold()
    matches = {}
    for workload in workloads:
        if query in workload.name.casefold() and workload.id not in matches:
            matches[workload.id] = workload.model_dump(
                include={"id", "name", "platform", "inventory_id", "path"}
            )
    return list(matches.values())


def _resolve_workload(api: VeeamAPI, workload: str, *, require_unique_name: bool = False) -> BackupObject:
    try:
        objects = api.get_backup_objects()
    except Exception as exc:
        raise ToolError("Unable to retrieve backup objects from Veeam.") from exc

    for obj in objects:
        if obj.id == workload:
            if require_unique_name and any(other.id != obj.id and other.name == obj.name for other in objects):
                raise ToolError(f"Cannot separate backup history for workloads sharing the name {obj.name!r}.")
            return obj

    matches = {obj.id: obj for obj in objects if obj.name == workload}
    if not matches:
        raise ToolError(f"No backup object found for {workload!r}.")
    if len(matches) > 1:
        candidates = ", ".join(f"{obj.id} ({obj.path or 'path unknown'})" for obj in matches.values())
        raise ToolError(f"Multiple workloads named {workload!r}. Use a backup-object UUID: {candidates}")
    return next(iter(matches.values()))


def _get_backup_attempts(
    api: VeeamAPI,
    obj: BackupObject,
    created_after: AwareDatetime | None = None,
    created_before: AwareDatetime | None = None,
) -> list[dict]:
    try:
        tasks = api.get_sessions(
            workload_name=obj.name,
            task_type="Backup",
            created_after=created_after,
            created_before=created_before,
        )
        tasks = [task for task in tasks if task.name == obj.name]
        parents = {sid: api.get_parent_session(sid) for sid in dict.fromkeys(task.session_id for task in tasks)}
    except Exception as exc:
        raise ToolError("Unable to retrieve backup history or parent sessions from Veeam.") from exc

    kinds = {"BackupJob": "primary", "BackupCopyJob": "copy"}
    attempts = []
    for task in sorted(tasks, key=lambda task: task.start_time, reverse=True):
        parent = parents[task.session_id]
        session_type = parent.get("sessionType")
        attempts.append({
            **task.model_dump(),
            "job_id": parent.get("jobId"),
            "session_name": parent.get("name"),
            "session_type": session_type,
            "backup_kind": kinds.get(session_type),
        })
    return attempts


@mcp.tool
def get_workload_backup_history(
    workload: str,
    ctx: Context,
    created_after: AwareDatetime | None = None,
    created_before: AwareDatetime | None = None,
) -> list[dict]:
    """List backup and copy attempts for an exact VM name or backup-object UUID, newest first.

    Optional task start bounds are exclusive and require a timezone offset. Task messages
    describe what Veeam reported; they do not establish the underlying cause of a failure.
    """
    if created_after is not None and created_before is not None and created_after >= created_before:
        raise ToolError("created_after must be earlier than created_before.")

    api: VeeamAPI = ctx.lifespan_context["veeam_api"]
    obj = _resolve_workload(api, workload, require_unique_name=True)
    return _get_backup_attempts(api, obj, created_after, created_before)


@mcp.tool
def get_workload_restore_points(workload: str, ctx: Context) -> list[dict]:
    """List recorded restore points for an exact VM name or backup-object UUID, newest first.

    Offline points are included. Advertised operations and repository status do not prove recoverability.
    """
    api: VeeamAPI = ctx.lifespan_context["veeam_api"]
    obj = _resolve_workload(api, workload)
    try:
        points = api.get_backup_object_restore_points(obj.id)
        if not points:
            return []
        backups = {bid: api.get_backup(bid) for bid in dict.fromkeys(point.backup_id for point in points)}
        job_ids = dict.fromkeys(backup.job_id for backup in backups.values() if backup.job_id)
        jobs = {jid: api.get_job(jid) for jid in job_ids}
        repositories = {repo.id: repo for repo in api.get_repositories()}
    except Exception as exc:
        raise ToolError("Unable to retrieve restore points or their backup context from Veeam.") from exc

    results = []
    for point in sorted(points, key=lambda point: point.creation_time, reverse=True):
        backup = backups[point.backup_id]
        job = jobs.get(backup.job_id)
        repo = repositories.get(backup.repository_id)
        results.append({
            **point.model_dump(mode="json"),
            "backup_name": backup.name,
            "job_id": backup.job_id,
            "job_name": job.name if job else None,
            "job_type": job.type if job else backup.job_type,
            "repository_id": backup.repository_id,
            "repository_name": repo.name if repo else backup.repository_name,
            "repository_online": repo.online if repo else None,
        })
    return results


def _match_vm_selectors(obj: BackupObject, selectors: list[dict] | None) -> bool | None:
    if not isinstance(selectors, list):
        return None

    host = (obj.path or "").partition("\\")[0].casefold()
    uncertain = False
    for selector in selectors:
        if not isinstance(selector, dict) or selector.get("type") != "VirtualMachine":
            uncertain = True
            continue
        if selector.get("platform") not in (None, "VMware", "VSphere"):
            uncertain = True
            continue

        selector_id = selector.get("objectId")
        selector_host = (selector.get("hostName") or "").casefold()
        if selector_id and obj.inventory_id and selector_id != obj.inventory_id:
            continue
        if selector_host and host and selector_host != host:
            continue
        if selector_id and obj.inventory_id and selector_host and host:
            return True
        uncertain = True
    return None if uncertain else False


def _get_workload_jobs(api: VeeamAPI, obj: BackupObject) -> list[tuple[BackupJob, dict, bool | None]]:
    try:
        states = {state["id"]: state for state in api.get_jobs_states()["data"]}
        jobs = {jid: api.get_job(jid) for jid in states}
    except Exception as exc:
        raise ToolError("Unable to retrieve job configuration or states from Veeam.") from exc

    primary = {}
    if obj.platform in ("VMware", "VSphere"):
        for jid, job in jobs.items():
            if job.type not in ("Backup", "VSphereBackup") or job.virtual_machines is None:
                continue
            selection = job.virtual_machines
            included = _match_vm_selectors(obj, selection.get("includes"))
            excluded = _match_vm_selectors(obj, (selection.get("excludes") or {}).get("vms", []))
            if included is False or excluded is True:
                primary[jid] = False
            elif included is True and excluded is False:
                primary[jid] = True

    membership = dict(primary)
    if obj.platform in ("VMware", "VSphere"):
        for jid, job in jobs.items():
            if job.type != "BackupCopy" or job.source_objects is None:
                continue
            includes = job.source_objects.get("includes") or {}
            excludes = job.source_objects.get("excludes") or {}
            excluded = _match_vm_selectors(obj, excludes.get("objects", []))
            if excluded is True:
                membership[jid] = False
                continue

            sources = includes.get("jobs")
            if excluded is None or not isinstance(sources, list):
                continue
            if any(value for key, value in includes.items() if key != "jobs") or excludes.get("jobs"):
                continue

            source_membership = [
                primary.get(source.get("id")) if isinstance(source, dict) else None for source in sources
            ]
            if True in source_membership:
                membership[jid] = True
            elif all(value is False for value in source_membership):
                membership[jid] = False

    return [(job, states[jid], membership.get(jid)) for jid, job in jobs.items()]


@mcp.tool
def get_workload_backup_policy(workload: str, ctx: Context) -> dict:
    """Report schedules, retention, and destinations for confirmed jobs on an exact VM name or UUID.

    Membership is based on current configuration, not backup history. Unresolved job selections
    are listed separately rather than treated as exclusions.
    """
    api: VeeamAPI = ctx.lifespan_context["veeam_api"]
    obj = _resolve_workload(api, workload)
    jobs = _get_workload_jobs(api, obj)
    confirmed = [job for job, _, included in jobs if included is True]
    try:
        repositories = {repo.id: repo.name for repo in api.get_repositories()} if confirmed else {}
    except Exception as exc:
        raise ToolError("Unable to retrieve repository names from Veeam.") from exc

    return {
        "workload": {"id": obj.id, "name": obj.name},
        "jobs": [
            {
                **job.model_dump(exclude={"virtual_machines", "source_objects"}),
                "repository_name": repositories.get(job.repository_id),
            }
            for job in confirmed
        ],
        "unknown_membership_jobs": [
            {"id": job.id, "name": job.name, "type": job.type}
            for job, _, included in jobs if included is None
        ],
    }


@mcp.tool
def get_workload_backup_status(workload: str, ctx: Context) -> dict:
    """Summarize backup attempts and configured jobs for an exact VM name or backup-object UUID.

    Attempt results are specific to the VM. Job-level state can reflect other VMs in the same job.
    """
    api: VeeamAPI = ctx.lifespan_context["veeam_api"]
    obj = _resolve_workload(api, workload, require_unique_name=True)
    attempts = _get_backup_attempts(api, obj)
    completed = sorted(
        (attempt for attempt in attempts if attempt["end_time"] is not None),
        key=lambda attempt: attempt["end_time"],
        reverse=True,
    )
    latest_successes = {}
    for attempt in completed:
        if attempt["result"] == "Success":
            latest_successes.setdefault(attempt["backup_kind"], attempt)

    jobs = _get_workload_jobs(api, obj)
    return {
        "workload": {"id": obj.id, "name": obj.name},
        "latest_attempt": attempts[0] if attempts else None,
        "latest_completed_attempt": completed[0] if completed else None,
        "latest_successful_primary_backup": latest_successes.get("primary"),
        "latest_successful_copy": latest_successes.get("copy"),
        "configured_jobs": [
            {
                "id": job.id,
                "name": job.name,
                "type": job.type,
                "enabled": job.enabled,
                "job_state": {
                    "status": state.get("status"),
                    "last_result": state.get("lastResult"),
                    "last_run": state.get("lastRun"),
                    "next_run": state.get("nextRun"),
                    "session_id": state.get("sessionId"),
                    "progress_percent": state.get("progressPercent"),
                },
            }
            for job, state, included in jobs if included is True
        ],
        "unknown_membership_jobs": [
            {"id": job.id, "name": job.name, "type": job.type}
            for job, _, included in jobs if included is None
        ],
    }


@mcp.tool
def list_backup_jobs(ctx: Context) -> list[dict]:
    """List backup and copy job states. A stopped job is not necessarily disabled."""
    api: VeeamAPI = ctx.lifespan_context["veeam_api"]
    try:
        states = {state["id"]: state for state in api.get_jobs_states()["data"]}
    except Exception as exc:
        raise ToolError("Unable to retrieve job states from Veeam.") from exc

    return [
        {
            "id": job_id,
            "name": state.get("name"),
            "type": state.get("type"),
            "status": state.get("status"),
            "last_result": state.get("lastResult"),
            "last_run": state.get("lastRun"),
            "next_run": state.get("nextRun"),
            "repository_id": state.get("repositoryId"),
            "repository_name": state.get("repositoryName"),
            "progress_percent": state.get("progressPercent"),
        }
        for job_id, state in states.items()
    ]


@mcp.tool
def list_repositories(ctx: Context) -> list[dict]:
    """List backup repositories with capacity, utilization, and online state."""
    api: VeeamAPI = ctx.lifespan_context["veeam_api"]
    try:
        repositories = api.get_repositories()
    except Exception as exc:
        raise ToolError("Unable to retrieve repository states from Veeam.") from exc

    results = []
    for repo in repositories:
        utilization = None
        if repo.capacity_gb is not None and repo.capacity_gb > 0 and repo.used_gb is not None:
            utilization = round(100 * repo.used_gb / repo.capacity_gb, 2)
        results.append({**repo.model_dump(), "utilization_percent": utilization})
    return results


@mcp.tool
def get_backup_job(job_id: str, ctx: Context) -> dict:
    """Get configuration, operational state, and the configured repository for a job UUID."""
    api: VeeamAPI = ctx.lifespan_context["veeam_api"]
    try:
        job = api.get_job(job_id)
    except Exception as exc:
        raise ToolError("Unable to retrieve that job configuration from Veeam.") from exc

    state = next((state for state in list_backup_jobs(ctx) if state["id"] == job.id), None)
    repository = None
    if job.repository_id is not None:
        repository = next(
            (repo for repo in list_repositories(ctx) if repo["id"] == job.repository_id),
            None,
        )
    return {
        "configuration": job.model_dump(),
        "job_state": state,
        "repository": repository,
    }


@mcp.tool
def get_infrastructure_health(ctx: Context) -> dict:
    """Summarize job and repository observations, not a full health check or diagnosis."""
    jobs = list_backup_jobs(ctx)
    repositories = list_repositories(ctx)
    return {
        "job_count": len(jobs),
        "repository_count": len(repositories),
        "running_jobs": [job for job in jobs if job["status"] == "Running"],
        "jobs_with_failed_or_warning_last_result": [
            job for job in jobs if job["last_result"] in ("Failed", "Warning")
        ],
        "offline_repositories": [repo for repo in repositories if repo["online"] is False],
    }


if __name__ == "__main__":
    mcp.run()
