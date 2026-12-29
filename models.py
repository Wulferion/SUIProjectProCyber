
from datetime import datetime
from pydantic import BaseModel


class BackupObject(BaseModel):
    id: str
    name: str
    backup_id: str | None = None
    platform: str
    restore_points_count: int | None = None
    last_run_failed: bool | None = None
    size_bytes: int | None = None
    inventory_id: str | None = None
    path: str | None = None


class Backup(BaseModel):
    id: str
    name: str
    job_id: str | None = None
    job_type: str | None = None
    repository_id: str
    repository_name: str | None = None
    creation_time: datetime


class RestorePoint(BaseModel):
    id: str
    backup_id: str
    name: str
    creation_time: datetime
    type: str | None = None
    malware_status: str | None = None
    backup_file_id: str | None = None
    allowed_operations: list[str] | None = None


class BackupJob(BaseModel):
    id: str
    name: str
    type: str
    enabled: bool | None = None

    schedule: dict | None = None
    retention_policy: dict | None = None
    gfs_policy: dict | None = None

    repository_id: str | None = None
    virtual_machines: dict | None = None
    source_objects: dict | None = None


class BackupSession(BaseModel):
    id: str
    session_id: str
    name: str
    state: str
    result: str | None = None
    message: str | None = None

    start_time: datetime
    end_time: datetime | None = None

    restore_point_id: str | None = None
    transferred_bytes: int | None = None


class Repository(BaseModel):
    id: str
    name: str
    type: str

    capacity_gb: float | None = None
    free_gb: float | None = None
    used_gb: float | None = None
    online: bool | None = None
    out_of_date: bool | None = None
