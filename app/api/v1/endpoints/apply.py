from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.deps import get_current_active_user, get_candidate_user, get_hr_user
from app.models.models import User, UserRole, Apply, Vacancy, Resume, CompanyProfile, VacancyStatus
from app.schemas.schemas import ApplyCreate, ApplyStatusUpdate, ApplyOut, MessageResponse
from app.services.notification_service import create_notification
from app.services.email_service import send_apply_status_email

router = APIRouter(prefix="/apply", tags=["Apply"])


@router.post("/{vacancy_id}", response_model=ApplyOut, status_code=201)
def apply_to_vacancy(
    vacancy_id: int,
    data: ApplyCreate,
    current_user: User = Depends(get_candidate_user),
    db: Session = Depends(get_db)
):
    vacancy = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
    if not vacancy:
        raise HTTPException(status_code=404, detail="Vakansiya topilmadi")

    if vacancy.status != VacancyStatus.active:
        raise HTTPException(status_code=400, detail="Bu vakansiya yopilgan")


    if vacancy.deadline and vacancy.deadline < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Vakansiya muddati o'tgan")


    existing = db.query(Apply).filter(
        Apply.candidate_id == current_user.id,
        Apply.vacancy_id == vacancy_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Siz bu vakansiyaga allaqachon apply qilgansiz")


    if data.resume_id:
        resume = db.query(Resume).filter(
            Resume.id == data.resume_id, Resume.user_id == current_user.id
        ).first()
        if not resume:
            raise HTTPException(status_code=404, detail="Resume topilmadi")

    application = Apply(
        candidate_id=current_user.id,
        vacancy_id=vacancy_id,
        resume_id=data.resume_id,
        cover_letter=data.cover_letter
    )
    db.add(application)
    db.commit()
    db.refresh(application)


    company = vacancy.company
    if company:
        create_notification(
            db, company.user_id,
            title="Yangi ariza",
            message=f"{current_user.full_name} '{vacancy.title}' vakansiyasiga apply qildi",
            notification_type="new_apply",
            related_id=application.id
        )

    return application


@router.get("/my", response_model=List[ApplyOut])
def my_applications(
    current_user: User = Depends(get_candidate_user),
    db: Session = Depends(get_db)
):
    return db.query(Apply).filter(Apply.candidate_id == current_user.id)\
        .order_by(Apply.applied_at.desc()).all()


@router.delete("/{apply_id}", response_model=MessageResponse)
def cancel_application(
    apply_id: int,
    current_user: User = Depends(get_candidate_user),
    db: Session = Depends(get_db)
):
    application = db.query(Apply).filter(
        Apply.id == apply_id, Apply.candidate_id == current_user.id
    ).first()
    if not application:
        raise HTTPException(status_code=404, detail="Ariza topilmadi")

    db.delete(application)
    db.commit()
    return {"message": "Ariza bekor qilindi"}



@router.get("/vacancy/{vacancy_id}", response_model=List[ApplyOut])
def get_vacancy_applications(
    vacancy_id: int,
    current_user: User = Depends(get_hr_user),
    db: Session = Depends(get_db)
):
    vacancy = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
    if not vacancy:
        raise HTTPException(status_code=404, detail="Vakansiya topilmadi")


    company = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    if not company or vacancy.company_id != company.id:
        if current_user.role != UserRole.admin:
            raise HTTPException(status_code=403, detail="Ruxsat yo'q")

    return db.query(Apply).filter(Apply.vacancy_id == vacancy_id)\
        .order_by(Apply.applied_at.desc()).all()


@router.put("/{apply_id}/status", response_model=ApplyOut)
def update_apply_status(
    apply_id: int,
    data: ApplyStatusUpdate,
    current_user: User = Depends(get_hr_user),
    db: Session = Depends(get_db)
):
    application = db.query(Apply).filter(Apply.id == apply_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Ariza topilmadi")


    vacancy = application.vacancy
    company = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    if not company or vacancy.company_id != company.id:
        if current_user.role != UserRole.admin:
            raise HTTPException(status_code=403, detail="Ruxsat yo'q")

    application.status = data.status
    if data.hr_note:
        application.hr_note = data.hr_note

    db.commit()
    db.refresh(application)


    status_labels = {
        "pending": "Ko'rib chiqilmoqda",
        "reviewed": "Ko'rib chiqildi",
        "interview": "Intervyuga taklif",
        "accepted": "Qabul qilindi ✅",
        "rejected": "Rad etildi ❌"
    }
    create_notification(
        db, application.candidate_id,
        title="Ariza holati yangilandi",
        message=f"'{vacancy.title}' vakansiyasidagi arizangiz holati: {status_labels.get(data.status, data.status)}",
        notification_type="apply_status",
        related_id=apply_id
    )


    try:
        from app.tasks.email_tasks import send_apply_status_email_task
        send_apply_status_email_task.delay(apply_id, data.status)
    except Exception:
        pass

    return application
