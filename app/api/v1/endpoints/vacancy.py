from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

from app.db.session import get_db
from app.core.deps import get_current_active_user, get_hr_user
from app.models.models import User, UserRole, Vacancy, CompanyProfile, VacancyStatus, EmploymentType, ExperienceLevel
from app.schemas.schemas import VacancyCreate, VacancyUpdate, VacancyOut, VacancyList, MessageResponse

router = APIRouter(prefix="/vacancies", tags=["Vacancy"])


@router.get("/", response_model=VacancyList)
def list_vacancies(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None, description="Qidiruv: sarlavha, tavsif"),
    location: Optional[str] = Query(None),
    employment_type: Optional[EmploymentType] = Query(None),
    experience_level: Optional[ExperienceLevel] = Query(None),
    salary_min: Optional[int] = Query(None, ge=0),
    salary_max: Optional[int] = Query(None, ge=0),
    company_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Vacancy).filter(Vacancy.status == VacancyStatus.active)


    query = query.filter(
        or_(Vacancy.deadline == None, Vacancy.deadline > datetime.utcnow())
    )

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Vacancy.title.ilike(search_term),
                Vacancy.description.ilike(search_term),
                Vacancy.skills_required.ilike(search_term),
            )
        )

    if location:
        query = query.filter(Vacancy.location.ilike(f"%{location}%"))

    if employment_type:
        query = query.filter(Vacancy.employment_type == employment_type)

    if experience_level:
        query = query.filter(Vacancy.experience_level == experience_level)

    if salary_min is not None:
        query = query.filter(Vacancy.salary_min >= salary_min)

    if salary_max is not None:
        query = query.filter(Vacancy.salary_max <= salary_max)

    if company_id:
        query = query.filter(Vacancy.company_id == company_id)

    total = query.count()
    pages = (total + size - 1) // size
    items = query.order_by(Vacancy.created_at.desc()).offset((page - 1) * size).limit(size).all()

    return VacancyList(total=total, page=page, size=size, pages=pages, items=items)


@router.post("/", response_model=VacancyOut, status_code=201)
def create_vacancy(
    data: VacancyCreate,
    current_user: User = Depends(get_hr_user),
    db: Session = Depends(get_db)
):
    company = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    if not company:
        raise HTTPException(status_code=400, detail="Avval kompaniya profilini to'ldiring")

    vacancy = Vacancy(company_id=company.id, **data.dict())
    db.add(vacancy)
    db.commit()
    db.refresh(vacancy)
    return vacancy


@router.get("/my", response_model=List[VacancyOut])
def get_my_vacancies(
    current_user: User = Depends(get_hr_user),
    db: Session = Depends(get_db)
):
    company = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    if not company:
        return []
    return db.query(Vacancy).filter(Vacancy.company_id == company.id).order_by(Vacancy.created_at.desc()).all()


@router.get("/{vacancy_id}", response_model=VacancyOut)
def get_vacancy(vacancy_id: int, db: Session = Depends(get_db)):
    vacancy = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
    if not vacancy:
        raise HTTPException(status_code=404, detail="Vakansiya topilmadi")

    vacancy.views_count += 1
    db.commit()
    db.refresh(vacancy)
    return vacancy


@router.put("/{vacancy_id}", response_model=VacancyOut)
def update_vacancy(
    vacancy_id: int,
    data: VacancyUpdate,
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

    for field, value in data.dict(exclude_unset=True).items():
        setattr(vacancy, field, value)

    db.commit()
    db.refresh(vacancy)
    return vacancy


@router.delete("/{vacancy_id}", response_model=MessageResponse)
def delete_vacancy(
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

    db.delete(vacancy)
    db.commit()
    return {"message": "Vakansiya o'chirildi"}
