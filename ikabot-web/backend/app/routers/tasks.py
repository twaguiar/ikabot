from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import schemas
from .. import models
from ..dependencies import get_db
from ..workers.tasks import example_task

router = APIRouter()

@router.post("/accounts/{account_id}/tasks", response_model=schemas.Task)
def create_task_for_account(
    account_id: int, task: schemas.TaskCreate, db: Session = Depends(get_db)
):
    db_account = db.query(models.IkariamAccount).filter(models.IkariamAccount.id == account_id).first()
    if not db_account:
        raise HTTPException(status_code=404, detail="Account not found")

    # This is a synchronous call to Celery to start the task
    celery_task = example_task.delay(account_id)

    db_task = models.Task(
        celery_task_id=celery_task.id,
        account_id=account_id,
        task_type=task.task_type,
        task_config=task.task_config,
        status="PENDING",
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@router.get("/tasks/{task_id}", response_model=schemas.Task)
def read_task(task_id: int, db: Session = Depends(get_db)):
    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if db_task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return db_task
