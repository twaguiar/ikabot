from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class TaskBase(BaseModel):
    task_type: str
    task_config: str # JSON as string

class TaskCreate(TaskBase):
    pass

class Task(TaskBase):
    id: int
    celery_task_id: str
    account_id: int
    status: str
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None

    class Config:
        orm_mode = True
