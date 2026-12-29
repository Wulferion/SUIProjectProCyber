import fastapi
import json
from datetime import datetime
from pathlib import Path
from typing import Annotated
from urllib.parse import parse_qs

from pydantic import AwareDatetime


app = fastapi.FastAPI()
FIXTURES = json.loads(Path(__file__).with_name("fixtures.json").read_text(encoding="utf-8"))
ACCESS_TOKEN = "fake-access-token"
REFRESH_TOKEN = "fake-refresh-token"

Skip = Annotated[int, fastapi.Query(ge=0)]
Limit = Annotated[int, fastapi.Query(ge=1)]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/oauth2/token")
async def token(request: fastapi.Request):
    try:
        form = parse_qs((await request.body()).decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise fastapi.HTTPException(400, "Invalid form encoding") from exc

    grant = form.get("grant_type")
    if grant == ["password"]:
        valid = form.get("username") == [r"srv-veeambr\test"] and form.get("password") == ["test"]
    elif grant == ["refresh_token"]:
        valid = form.get("refresh_token") == [REFRESH_TOKEN]
    else:
        raise fastapi.HTTPException(400, "Unsupported grant type")
    if not valid:
        raise fastapi.HTTPException(401, "Invalid test credentials or refresh token")
    return {
        "access_token": ACCESS_TOKEN,
        "refresh_token": REFRESH_TOKEN,
        "expires_in": 3600,
        "token_type": "bearer",
    }


def require_bearer(authorization: Annotated[str | None, fastapi.Header()] = None):
    if authorization != f"Bearer {ACCESS_TOKEN}":
        raise fastapi.HTTPException(401, "Invalid test bearer token", headers={"WWW-Authenticate": "Bearer"})


api = fastapi.APIRouter(prefix="/api/v1", dependencies=[fastapi.Depends(require_bearer)])


def paginate(rows, skip, limit):
    page = rows[skip:skip + limit]
    return {
        "data": page,
        "pagination": {"total": len(rows), "count": len(page), "skip": skip, "limit": limit},
    }


def find_by_id(rows, item_id):
    for row in rows:
        if row["id"] == item_id:
            return row
    raise fastapi.HTTPException(404, f"Unknown ID: {item_id}")


def matches_name(name, pattern):
    text = pattern.strip("*")
    if pattern.startswith("*") and pattern.endswith("*"):
        return text in name
    if pattern.startswith("*"):
        return name.endswith(text)
    if pattern.endswith("*"):
        return name.startswith(text)
    return name == pattern


@api.get("/backupObjects")
def backup_objects(skip: Skip = 0, limit: Limit = 3):
    return paginate(FIXTURES["backupObjects"], skip, limit)


@api.get("/backupObjects/{object_id}/restorePoints")
def backup_object_restore_points(object_id: str, skip: Skip = 0, limit: Limit = 3):
    find_by_id(FIXTURES["backupObjects"], object_id)
    return paginate(FIXTURES["restorePointsByObject"].get(object_id, []), skip, limit)


@api.get("/restorePoints")
def restore_points(backupIdFilter: str | None = None, skip: Skip = 0, limit: Limit = 3):
    rows = [
        row
        for points in FIXTURES["restorePointsByObject"].values()
        for row in points
        if backupIdFilter is None or row["backupId"] == backupIdFilter
    ]
    return paginate(rows, skip, limit)


@api.get("/backups/{backup_id}")
def backup(backup_id: str):
    return find_by_id(FIXTURES["backups"], backup_id)


@api.get("/jobs/states")
def job_states(skip: Skip = 0, limit: Limit = 3):
    return paginate(FIXTURES["jobStates"], skip, limit)


@api.get("/jobs/{job_id}")
def job(job_id: str):
    return find_by_id(FIXTURES["jobs"], job_id)


@api.get("/taskSessions")
def task_sessions(
    nameFilter: str | None = None,
    typeFilter: str | None = None,
    createdAfterFilter: AwareDatetime | None = None,
    createdBeforeFilter: AwareDatetime | None = None,
    skip: Skip = 0,
    limit: Limit = 3,
):
    rows = []
    for row in FIXTURES["taskSessions"]:
        if nameFilter is not None and not matches_name(row["name"], nameFilter):
            continue
        if typeFilter is not None and row["type"] != typeFilter:
            continue
        created = datetime.fromisoformat(row["creationTime"])
        if createdAfterFilter is not None and created <= createdAfterFilter:
            continue
        if createdBeforeFilter is not None and created >= createdBeforeFilter:
            continue
        rows.append(row)
    return paginate(rows, skip, limit)


@api.get("/sessions/{session_id}")
def parent_session(session_id: str):
    return find_by_id(FIXTURES["sessions"], session_id)


@api.get("/backupInfrastructure/repositories/states")
def repository_states(skip: Skip = 0, limit: Limit = 3):
    return paginate(FIXTURES["repositoryStates"], skip, limit)


app.include_router(api)
