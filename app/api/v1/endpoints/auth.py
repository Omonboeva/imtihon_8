from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from app.db.session import get_db
from app.core.security import (
    get_password_hash, verify_password,
    create_access_token, create_refresh_token, decode_token
)
from app.core.deps import get_current_active_user
from app.core.config import settings
from app.models.models import User, UserRole, RefreshToken, CandidateProfile, CompanyProfile
from app.schemas.schemas import (
    UserRegister, UserLogin, Token, TokenRefresh,
    ChangePassword, UserOut, MessageResponse
)
from app.services.notification_service import create_notification

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: UserRegister, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Bu email allaqachon ro'yxatdan o'tgan")

    user = User(
        email=data.email,
        hashed_password=get_password_hash(data.password),
        full_name=data.full_name,
        role=data.role,
    )
    db.add(user)
    db.flush()


    if data.role == UserRole.candidate:
        db.add(CandidateProfile(user_id=user.id))
    elif data.role == UserRole.hr:
        db.add(CompanyProfile(user_id=user.id, company_name=data.full_name))

    db.commit()
    db.refresh(user)

    create_notification(
        db, user.id,
        title="Xush kelibsiz!",
        message=f"Jobify platformasiga xush kelibsiz, {user.full_name}!",
        notification_type="welcome"
    )
    return user


@router.post("/login", response_model=Token)
def login(data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Email yoki parol noto'g'ri")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Akkaunt bloklangan")

    access_token = create_access_token({"sub": str(user.id)})
    refresh_token_str = create_refresh_token({"sub": str(user.id)})


    rt = RefreshToken(
        token=refresh_token_str,
        user_id=user.id,
        expires_at=datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )
    db.add(rt)
    db.commit()

    return Token(access_token=access_token, refresh_token=refresh_token_str)


@router.post("/logout", response_model=MessageResponse)
def logout(data: TokenRefresh, db: Session = Depends(get_db)):
    rt = db.query(RefreshToken).filter(
        RefreshToken.token == data.refresh_token,
        RefreshToken.is_revoked == False
    ).first()
    if rt:
        rt.is_revoked = True
        db.commit()
    return {"message": "Muvaffaqiyatli chiqildi"}


@router.post("/refresh", response_model=Token)
def refresh_token(data: TokenRefresh, db: Session = Depends(get_db)):
    payload = decode_token(data.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Yaroqsiz refresh token")

    rt = db.query(RefreshToken).filter(
        RefreshToken.token == data.refresh_token,
        RefreshToken.is_revoked == False
    ).first()
    if not rt or rt.expires_at < datetime.utcnow():
        raise HTTPException(status_code=401, detail="Refresh token muddati o'tgan")


    rt.is_revoked = True

    user_id = payload.get("sub")
    new_access = create_access_token({"sub": user_id})
    new_refresh = create_refresh_token({"sub": user_id})

    new_rt = RefreshToken(
        token=new_refresh,
        user_id=int(user_id),
        expires_at=datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )
    db.add(new_rt)
    db.commit()

    return Token(access_token=new_access, refresh_token=new_refresh)


@router.post("/change-password", response_model=MessageResponse)
def change_password(
    data: ChangePassword,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not verify_password(data.old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Joriy parol noto'g'ri")

    current_user.hashed_password = get_password_hash(data.new_password)
    db.commit()
    return {"message": "Parol muvaffaqiyatli o'zgartirildi"}


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_active_user)):
    return current_user
