from pydantic import BaseModel, EmailStr, validator, Field
from typing import Optional, List
from datetime import datetime, date
from app.models.models import UserRole, ApplyStatus, VacancyStatus, EmploymentType, ExperienceLevel



class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=2)
    role: UserRole = UserRole.candidate

    @validator("password")
    def password_strength(cls, v):
        if not any(c.isdigit() for c in v):
            raise ValueError("Parolda kamida bitta raqam bo'lishi kerak")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefresh(BaseModel):
    refresh_token: str


class ChangePassword(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=8)



class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True



class CandidateProfileCreate(BaseModel):
    phone: Optional[str] = None
    date_of_birth: Optional[date] = None
    address: Optional[str] = None
    bio: Optional[str] = None
    skills: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None


class CandidateProfileUpdate(CandidateProfileCreate):
    pass


class CandidateProfileOut(CandidateProfileCreate):
    id: int
    user_id: int
    avatar_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True



class CompanyProfileCreate(BaseModel):
    company_name: str = Field(..., min_length=2)
    description: Optional[str] = None
    industry: Optional[str] = None
    company_size: Optional[str] = None
    website: Optional[str] = None
    location: Optional[str] = None


class CompanyProfileUpdate(CompanyProfileCreate):
    company_name: Optional[str] = None


class CompanyProfileOut(CompanyProfileCreate):
    id: int
    user_id: int
    logo_url: Optional[str] = None
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ResumeCreate(BaseModel):
    title: str = Field(..., min_length=2)
    summary: Optional[str] = None
    experience: Optional[str] = None
    education: Optional[str] = None
    skills: Optional[str] = None
    languages: Optional[str] = None
    is_default: bool = False


class ResumeUpdate(ResumeCreate):
    title: Optional[str] = None


class ResumeOut(BaseModel):
    id: int
    user_id: int
    title: str
    file_url: Optional[str] = None
    file_name: Optional[str] = None
    file_size: Optional[int] = None
    summary: Optional[str] = None
    experience: Optional[str] = None
    education: Optional[str] = None
    skills: Optional[str] = None
    languages: Optional[str] = None
    is_default: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True



class VacancyCreate(BaseModel):
    title: str = Field(..., min_length=3)
    description: str = Field(..., min_length=10)
    requirements: Optional[str] = None
    responsibilities: Optional[str] = None
    location: Optional[str] = None
    salary_min: Optional[int] = Field(None, ge=0)
    salary_max: Optional[int] = Field(None, ge=0)
    currency: str = "UZS"
    employment_type: EmploymentType = EmploymentType.full_time
    experience_level: ExperienceLevel = ExperienceLevel.junior
    skills_required: Optional[str] = None
    deadline: Optional[datetime] = None

    @validator("salary_max")
    def salary_max_gt_min(cls, v, values):
        if v and values.get("salary_min") and v < values["salary_min"]:
            raise ValueError("Maksimal maosh minimal maoshdan katta bo'lishi kerak")
        return v


class VacancyUpdate(VacancyCreate):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[VacancyStatus] = None


class VacancyOut(BaseModel):
    id: int
    company_id: int
    title: str
    description: str
    requirements: Optional[str] = None
    responsibilities: Optional[str] = None
    location: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    currency: str
    employment_type: EmploymentType
    experience_level: ExperienceLevel
    skills_required: Optional[str] = None
    status: VacancyStatus
    deadline: Optional[datetime] = None
    views_count: int
    created_at: datetime
    company: Optional[CompanyProfileOut] = None

    class Config:
        from_attributes = True


class VacancyList(BaseModel):
    total: int
    page: int
    size: int
    pages: int
    items: List[VacancyOut]



class ApplyCreate(BaseModel):
    resume_id: Optional[int] = None
    cover_letter: Optional[str] = None


class ApplyStatusUpdate(BaseModel):
    status: ApplyStatus
    hr_note: Optional[str] = None


class ApplyOut(BaseModel):
    id: int
    candidate_id: int
    vacancy_id: int
    resume_id: Optional[int] = None
    cover_letter: Optional[str] = None
    status: ApplyStatus
    hr_note: Optional[str] = None
    applied_at: datetime
    updated_at: datetime
    candidate: Optional[UserOut] = None
    vacancy: Optional[VacancyOut] = None

    class Config:
        from_attributes = True



class FavoriteOut(BaseModel):
    id: int
    user_id: int
    vacancy_id: int
    created_at: datetime
    vacancy: Optional[VacancyOut] = None

    class Config:
        from_attributes = True



class NotificationOut(BaseModel):
    id: int
    user_id: int
    title: str
    message: str
    is_read: bool
    notification_type: Optional[str] = None
    related_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True



class AdminUserUpdate(BaseModel):
    is_active: Optional[bool] = None
    is_verified: Optional[bool] = None
    role: Optional[UserRole] = None



class MessageResponse(BaseModel):
    message: str


class PaginationParams(BaseModel):
    page: int = Field(1, ge=1)
    size: int = Field(20, ge=1, le=100)
