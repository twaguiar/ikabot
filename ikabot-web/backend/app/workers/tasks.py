from ..celery_app import celery_app
from .. import models
from ..database import SessionLocal
from ...ikabot_core.client import IkariamClient

def get_db():
    return SessionLocal()

@celery_app.task(bind=True)
def example_task(self, account_id: int):
    """An example task that simulates a long-running operation."""
    db = get_db()
    account = db.query(models.IkariamAccount).filter(models.IkariamAccount.id == account_id).first()
    if not account:
        self.update_state(state='FAILURE', meta={'exc': 'Account not found'})
        return

    # Here you would decrypt the password and instantiate the IkariamClient
    # For now, we'll just simulate a login and some work
    print(f"Starting task for account: {account.account_name}")

    # Simulate login
    import time
    time.sleep(5)

    # Simulate some work
    print("Doing some work...")
    time.sleep(10)

    print(f"Task for account {account.account_name} completed.")
    return {'status': 'Completed'}
