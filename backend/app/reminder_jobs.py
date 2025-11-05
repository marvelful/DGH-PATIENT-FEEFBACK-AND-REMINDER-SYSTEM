from fastapi import APIRouter, Depends
from typing import List, Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session
from db.database import get_db
from db.models import ReminderJob

router = APIRouter()


class ReminderJobOut(BaseModel):
    id: int
    appointment_id: int
    type: str
    run_at: str
    status: str
    attempts: int
    last_error: Optional[str] = None

    class Config:
        from_attributes = True


@router.get("/", response_model=List[ReminderJobOut])
def list_jobs(appointment_id: Optional[int] = None, status: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(ReminderJob)
    if appointment_id is not None:
        q = q.filter(ReminderJob.appointment_id == appointment_id)
    if status is not None:
        q = q.filter(ReminderJob.status == status)
    jobs = q.order_by(ReminderJob.run_at.desc()).limit(200).all()
    return [
        ReminderJobOut(
            id=j.id,
            appointment_id=j.appointment_id,
            type=j.type,
            run_at=j.run_at.isoformat(),
            status=j.status,
            attempts=j.attempts,
            last_error=j.last_error,
        )
        for j in jobs
    ]