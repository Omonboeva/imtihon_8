from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.deps import get_current_active_user, get_candidate_user, get_admin_user
from app.models.models import User, UserRole, Favorite, Vacancy, Notification
from app.schemas.schemas import (
    FavoriteOut, NotificationOut, MessageResponse,
    AdminUserUpdate, UserOut
)


favorites_router = APIRouter(prefix="/favorites", tags=["Favorites"])


@favorites_router.get("/", response_model=List[FavoriteOut])
def list_favorites(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    return db.query(Favorite).filter(Favorite.user_id == current_user.id).all()


@favorites_router.post("/{vacancy_id}", response_model=FavoriteOut, status_code=201)
def add_favorite(
    vacancy_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    vacancy = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
    if not vacancy:
        raise HTTPException(status_code=404, detail="Vakansiya topilmadi")

    existing = db.query(Favorite).filter(
        Favorite.user_id == current_user.id, Favorite.vacancy_id == vacancy_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Allaqachon saralanganlarga qo'shilgan")

    fav = Favorite(user_id=current_user.id, vacancy_id=vacancy_id)
    db.add(fav)
    db.commit()
    db.refresh(fav)
    return fav


@favorites_router.delete("/{vacancy_id}", response_model=MessageResponse)
def remove_favorite(
    vacancy_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    fav = db.query(Favorite).filter(
        Favorite.user_id == current_user.id, Favorite.vacancy_id == vacancy_id
    ).first()
    if not fav:
        raise HTTPException(status_code=404, detail="Topilmadi")

    db.delete(fav)
    db.commit()
    return {"message": "Saralanganllardan o'chirildi"}



notifications_router = APIRouter(prefix="/notifications", tags=["Notifications"])


@notifications_router.get("/", response_model=List[NotificationOut])
def list_notifications(
    unread_only: bool = Query(False),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    q = db.query(Notification).filter(Notification.user_id == current_user.id)
    if unread_only:
        q = q.filter(Notification.is_read == False)
    return q.order_by(Notification.created_at.desc()).limit(50).all()


@notifications_router.post("/{notification_id}/read", response_model=MessageResponse)
def mark_read(
    notification_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    notif = db.query(Notification).filter(
        Notification.id == notification_id, Notification.user_id == current_user.id
    ).first()
    if not notif:
        raise HTTPException(status_code=404, detail="Bildirishnoma topilmadi")

    notif.is_read = True
    db.commit()
    return {"message": "O'qildi"}


@notifications_router.post("/read-all", response_model=MessageResponse)
def mark_all_read(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    db.query(Notification).filter(
        Notification.user_id == current_user.id, Notification.is_read == False
    ).update({"is_read": True})
    db.commit()
    return {"message": "Barcha bildirishnomalar o'qildi"}



admin_router = APIRouter(prefix="/admin", tags=["Admin"])


@admin_router.get("/users", response_model=List[UserOut])
def admin_list_users(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    role: Optional[UserRole] = Query(None),
    is_active: Optional[bool] = Query(None),
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    q = db.query(User)
    if role:
        q = q.filter(User.role == role)
    if is_active is not None:
        q = q.filter(User.is_active == is_active)
    return q.offset((page - 1) * size).limit(size).all()


@admin_router.put("/users/{user_id}", response_model=UserOut)
def admin_update_user(
    user_id: int,
    data: AdminUserUpdate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    for field, value in data.dict(exclude_unset=True).items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)
    return user


@admin_router.delete("/users/{user_id}", response_model=MessageResponse)
def admin_delete_user(
    user_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="O'zingizni o'chirolmaysiz")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    db.delete(user)
    db.commit()
    return {"message": "Foydalanuvchi o'chirildi"}


@admin_router.get("/stats")
def admin_stats(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    from app.models.models import Vacancy, Apply, Resume
    return {
        "total_users": db.query(User).count(),
        "total_candidates": db.query(User).filter(User.role == UserRole.candidate).count(),
        "total_hr": db.query(User).filter(User.role == UserRole.hr).count(),
        "total_vacancies": db.query(Vacancy).count(),
        "total_applications": db.query(Apply).count(),
        "total_resumes": db.query(Resume).count(),
    }
