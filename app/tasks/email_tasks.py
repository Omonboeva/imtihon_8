from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "jobify",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Tashkent",
    enable_utc=True,
)


@celery_app.task(name="send_apply_status_email_task")
def send_apply_status_email_task(apply_id: int, status: str):
    from app.db.session import SessionLocal
    from app.models.models import Apply
    from app.services.email_service import send_apply_status_email

    db = SessionLocal()
    try:
        application = db.query(Apply).filter(Apply.id == apply_id).first()
        if application and application.candidate:
            send_apply_status_email(
                user_email=application.candidate.email,
                user_name=application.candidate.full_name,
                vacancy_title=application.vacancy.title,
                status=status
            )
    finally:
        db.close()


@celery_app.task(name="send_welcome_email_task")
def send_welcome_email_task(user_id: int):
    from app.db.session import SessionLocal
    from app.models.models import User
    from app.services.email_service import send_welcome_email

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            send_welcome_email(user.email, user.full_name)
    finally:
        db.close()
