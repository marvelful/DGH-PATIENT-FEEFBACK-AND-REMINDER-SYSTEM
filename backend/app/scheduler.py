import asyncio
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from db.database import SessionLocal
from db.models import ReminderJob, Appointment, Doctor, Patient
from app.notification import send_sms, send_email

POLL_INTERVAL_SECONDS = 5
MAX_ATTEMPTS = 5


def _compose_messages(appointment: Appointment, patient: Patient, doctor: Doctor, job_type: str):
    appt_dt_str = f"{appointment.date} {appointment.time}"
    patient_name = f"{patient.first_name} {patient.last_name}".strip() if patient else "Patient"
    doctor_name = doctor.name if doctor else "Doctor"

    if job_type == "created_10s":
        sms = f"Appointment created for {appt_dt_str} with Dr {doctor_name}. We'll remind you a day before. - DGH"
        subject = "Appointment Created"
        body = f"Hello {patient_name},<br/>Your appointment is scheduled for <b>{appt_dt_str}</b> with Dr {doctor_name}. We will remind you a day before.<br/><br/>- Douala General Hospital"
    else:
        sms = f"Reminder: Appointment tomorrow {appt_dt_str} with Dr {doctor_name}. - DGH"
        subject = "Appointment Reminder - Tomorrow"
        body = f"Hello {patient_name},<br/>This is a reminder for your appointment on <b>{appt_dt_str}</b> with Dr {doctor_name}.<br/><br/>- Douala General Hospital"
    return sms, subject, body


def schedule_appointment_jobs(db: Session, appointment: Appointment):
    """Create two jobs for the appointment if they don't already exist."""
    now = datetime.utcnow()
    # Combine date/time strings to datetime (naive)
    try:
        due_dt = datetime.strptime(f"{appointment.date} {appointment.time}", "%Y-%m-%d %H:%M")
    except ValueError:
        # Fallback: if seconds provided
        due_dt = datetime.strptime(f"{appointment.date} {appointment.time}", "%Y-%m-%d %H:%M:%S")

    jobs = [
        ("created_10s", now + timedelta(seconds=10)),
        ("due_minus_1d", max(now + timedelta(seconds=5), due_dt - timedelta(days=1))),
    ]

    for jtype, run_at in jobs:
        idem = f"{appointment.id}:{jtype}"
        exists = db.query(ReminderJob).filter(ReminderJob.idempotency_key == idem).first()
        if exists:
            continue
        job = ReminderJob(
            appointment_id=appointment.id,
            type=jtype,
            run_at=run_at,
            status="pending",
            attempts=0,
            idempotency_key=idem,
        )
        db.add(job)
    db.commit()


async def _process_due_jobs_once():
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        jobs = (
            db.query(ReminderJob)
            .filter(ReminderJob.status == "pending", ReminderJob.run_at <= now)
            .order_by(ReminderJob.run_at.asc())
            .limit(20)
            .all()
        )
        for job in jobs:
            try:
                job.status = "processing"
                db.commit()

                appt = db.query(Appointment).filter(Appointment.id == job.appointment_id).first()
                if not appt:
                    job.status = "failed"
                    job.last_error = "Appointment not found"
                    db.commit()
                    continue
                patient = db.query(Patient).filter(Patient.id == appt.patient_id).first()
                doctor = db.query(Doctor).filter(Doctor.id == appt.doctor_id).first()

                sms_text, subject, email_body = _compose_messages(appt, patient, doctor, job.type)
                sms_ok = True
                email_ok = True

                if patient and patient.phone_number:
                    sms_ok, sms_info = send_sms(patient.phone_number, sms_text)
                    if not sms_ok:
                        job.last_error = f"SMS error: {sms_info}"

                if patient and patient.email:
                    email_ok, email_info = send_email(
                        to_email=patient.email,
                        subject=subject,
                        body_text=email_body,
                        body_html=email_body,
                    )
                    if not email_ok:
                        job.last_error = (job.last_error + "; " if job.last_error else "") + f"Email error: {email_info}"

                if sms_ok and email_ok:
                    job.status = "done"
                else:
                    job.attempts += 1
                    if job.attempts >= MAX_ATTEMPTS:
                        job.status = "failed"
                    else:
                        job.status = "pending"
                        # Exponential backoff: 1m, 2m, 4m, 8m, 16m
                        delay_seconds = min(60 * (2 ** (job.attempts - 1)), 3600)
                        job.run_at = datetime.utcnow() + timedelta(seconds=delay_seconds)
                db.commit()
            except Exception as e:
                # Ensure we don't leave job stuck in processing
                job.attempts = (job.attempts or 0) + 1
                job.last_error = str(e)
                job.status = "pending" if job.attempts < MAX_ATTEMPTS else "failed"
                if job.status == "pending":
                    job.run_at = datetime.utcnow() + timedelta(minutes=1)
                db.commit()
    finally:
        db.close()


async def dispatcher_loop(stop_event: asyncio.Event):
    while not stop_event.is_set():
        await _process_due_jobs_once()
        try:
            await asyncio.wait_for(stop_event.wait(), timeout=POLL_INTERVAL_SECONDS)
        except asyncio.TimeoutError:
            continue


def start_dispatcher(app):
    app.state.reminder_stop_event = asyncio.Event()
    app.state.reminder_task = asyncio.create_task(dispatcher_loop(app.state.reminder_stop_event))


async def stop_dispatcher(app):
    stop_event = getattr(app.state, "reminder_stop_event", None)
    task = getattr(app.state, "reminder_task", None)
    if stop_event and task:
        stop_event.set()
        try:
            await task
        except Exception:
            pass