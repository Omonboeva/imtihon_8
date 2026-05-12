import os
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.deps import get_current_active_user, get_candidate_user
from app.core.config import settings
from app.models.models import User, Resume
from app.schemas.schemas import ResumeCreate, ResumeUpdate, ResumeOut, MessageResponse

router = APIRouter(prefix="/resumes", tags=["Resume"])


@router.get("/", response_model=List[ResumeOut])
def list_resumes(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    return db.query(Resume).filter(Resume.user_id == current_user.id).all()


@router.post("/", response_model=ResumeOut, status_code=201)
def create_resume(
    data: ResumeCreate,
    current_user: User = Depends(get_candidate_user),
    db: Session = Depends(get_db)
):
    if data.is_default:
        db.query(Resume).filter(Resume.user_id == current_user.id).update({"is_default": False})

    resume = Resume(user_id=current_user.id, **data.dict())
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume


@router.get("/{resume_id}", response_model=ResumeOut)
def get_resume(
    resume_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume topilmadi")
    if resume.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Ruxsat yo'q")
    return resume


@router.put("/{resume_id}", response_model=ResumeOut)
def update_resume(
    resume_id: int,
    data: ResumeUpdate,
    current_user: User = Depends(get_candidate_user),
    db: Session = Depends(get_db)
):
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume topilmadi")

    if data.is_default:
        db.query(Resume).filter(Resume.user_id == current_user.id).update({"is_default": False})

    for field, value in data.dict(exclude_unset=True).items():
        setattr(resume, field, value)

    db.commit()
    db.refresh(resume)
    return resume


@router.delete("/{resume_id}", response_model=MessageResponse)
def delete_resume(
    resume_id: int,
    current_user: User = Depends(get_candidate_user),
    db: Session = Depends(get_db)
):
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume topilmadi")


    if resume.file_url:
        file_path = resume.file_url.lstrip("/")
        if os.path.exists(file_path):
            os.remove(file_path)

    db.delete(resume)
    db.commit()
    return {"message": "Resume o'chirildi"}


@router.post("/{resume_id}/upload-pdf", response_model=ResumeOut)
async def upload_resume_pdf(
    resume_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_candidate_user),
    db: Session = Depends(get_db)
):
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume topilmadi")


    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Faqat PDF fayl yuklanishi mumkin")

    content = await file.read()
    if len(content) > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="Fayl hajmi 5MB dan oshmasligi kerak")

    upload_dir = os.path.join(settings.UPLOAD_DIR, "resumes")
    os.makedirs(upload_dir, exist_ok=True)


    if resume.file_url:
        old_path = resume.file_url.lstrip("/")
        if os.path.exists(old_path):
            os.remove(old_path)

    filename = f"resume_{current_user.id}_{resume_id}.pdf"
    filepath = os.path.join(upload_dir, filename)

    with open(filepath, "wb") as f:
        f.write(content)

    resume.file_url = f"/uploads/resumes/{filename}"
    resume.file_name = file.filename
    resume.file_size = len(content)
    db.commit()
    db.refresh(resume)
    return resume
