"""Administrator-only account management."""
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from backend.api.dependencies.auth import get_db, require_admin, require_trusted_origin
from backend.api.schemas.auth import UserResponse
from backend.api.schemas.health import ErrorResponse
from backend.core.models import User
from backend.security.users import create_user, DuplicateEmailError, activate_user, deactivate_user

router = APIRouter(prefix="/api/v1/admin/users", tags=["Administration"],
    dependencies=[Depends(require_admin)], responses={
        401: {"model": ErrorResponse}, 403: {"model": ErrorResponse}})

class CreateUserRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: str = Field(min_length=1, max_length=320)
    password: str = Field(min_length=15, max_length=128, repr=False)
    role: Literal["user", "admin"] = "user"

class UpdateUserRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    is_active: bool

@router.get("", response_model=list[UserResponse])
def list_users(offset: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=100), db: Session = Depends(get_db)):
    return [UserResponse.model_validate(u) for u in db.scalars(select(User).order_by(User.id).offset(offset).limit(limit)).all()]

@router.post("", response_model=UserResponse, status_code=201, dependencies=[Depends(require_trusted_origin)])
def add_user(payload: CreateUserRequest, db: Session = Depends(get_db)):
    try:
        user = create_user(db, email=payload.email, password=payload.password, role=payload.role)
        result = UserResponse.model_validate(user)
        db.commit()
        return result
    except DuplicateEmailError:
        db.rollback()
        raise HTTPException(409, "Email already registered.") from None
    except ValueError:
        db.rollback()
        raise HTTPException(422, "Invalid email or password.") from None
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Account conflicts with database constraints.") from None

@router.patch("/{user_id}", response_model=UserResponse, dependencies=[Depends(require_trusted_origin)])
def update_user(user_id: int, payload: UpdateUserRequest, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(404, "User not found.")
    # Administrator deactivation is deliberately excluded to prevent lockout.
    if user.role == "admin" and not payload.is_active:
        raise HTTPException(403, "Administrator accounts cannot be deactivated here.")
    if payload.is_active:
        activate_user(db, user)
    else:
        deactivate_user(db, user)
    result = UserResponse.model_validate(user)
    db.commit()
    return result
