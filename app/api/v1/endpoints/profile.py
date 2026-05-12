import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.deps import get_current_active_user, get_candidate_user, get_hr_user
from app.core.config import settings
from app.models.models import User, UserRole, CandidateProfile, CompanyProfile
from app.schemas.schemas import (
    CandidateProfileCreate, CandidateProfileUpdate, CandidateProfileOut,
    CompanyProfileCreate, CompanyProfileUpdate, CompanyProfileOut, MessageResponse
)

router = APIRouter(prefix="/profile", tags=["Profile"])




@router.get("/candidate", response_model=CandidateProfileOut)
def get_candidate_profile(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    profile = db.query(CandidateProfile).filter(CandidateProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profil topilmadi")
    return profile


@router.put("/candidate", response_model=CandidateProfileOut)
def update_candidate_profile(
    data: CandidateProfileUpdate,
    current_user: User = Depends(get_candidate_user),
    db: Session = Depends(get_db)
):
    profile = db.query(CandidateProfile).filter(CandidateProfile.user_id == current_user.id).first()
    if not profile:
        profile = CandidateProfile(user_id=current_user.id)
        db.add(profile)

    for field, value in data.dict(exclude_unset=True).items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)
    return profile


@router.post("/candidate/avatar", response_model=MessageResponse)
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_candidate_user),
    db: Session = Depends(get_db)
):
    allowed_types = ["image/jpeg", "image/png", "image/webp"]
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Faqat JPEG, PNG yoki WebP ruxsat etiladi")

    content = await file.read()
    if len(content) > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="Fayl hajmi 5MB dan oshmasligi kerak")

    upload_dir = os.path.join(settings.UPLOAD_DIR, "avatars")
    os.makedirs(upload_dir, exist_ok=True)
    ext = file.filename.split(".")[-1]
    filename = f"avatar_{current_user.id}.{ext}"
    filepath = os.path.join(upload_dir, filename)

    with open(filepath, "wb") as f:
        f.write(content)

    profile = db.query(CandidateProfile).filter(CandidateProfile.user_id == current_user.id).first()
    profile.avatar_url = f"/uploads/avatars/{filename}"
    db.commit()

    return {"message": "Avatar muvaffaqiyatli yuklandi"}



@router.get("/company", response_model=CompanyProfileOut)
def get_company_profile(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Kompaniya profili topilmadi")
    return profile


@router.put("/company", response_model=CompanyProfileOut)
def update_company_profile(
    data: CompanyProfileUpdate,
    current_user: User = Depends(get_hr_user),
    db: Session = Depends(get_db)
):
    profile = db.query(CompanyProfile).filter(CompanyProfile.user_id == current_user.id).first()
    if not profile:
        profile = CompanyProfile(user_id=current_user.id, company_name=current_user.full_name)
        db.add(profile)

    for field, value in data.dict(exclude_unset=True).items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)
    return profile


@router.get("/company/{company_id}", response_model=CompanyProfileOut)
def get_public_company_profile(company_id: int, db: Session = Depends(get_db)):
    profile = db.query(CompanyProfile).filter(CompanyProfile.id == company_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Kompaniya topilmadi")
    return profile
