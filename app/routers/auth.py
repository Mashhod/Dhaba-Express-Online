"""Register, log in, and who am I. (Milestone 4)

Docs: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import select

from app.database import SessionDep
from app.errors import UsernameTaken
from app.models import User
from app.schemas import Token, UserCreate, UserPublic
from app.security import CurrentUser, authenticate, create_access_token, hash_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201, response_model=UserPublic)
def register(user_in: UserCreate, session: SessionDep):
    """Register a new user."""
    existing = session.exec(select(User).where(User.username == user_in.username)).first()
    if existing:
        raise UsernameTaken()
    user = User(
        username=user_in.username,
        password_hash=hash_password(user_in.password),
        role="customer",
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return UserPublic.model_validate(user)


@router.post("/token", response_model=Token)
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: SessionDep,
):
    """Log in and get a token."""
    user = authenticate(session, form.username, form.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=create_access_token(user.username))


@router.get("/me", response_model=UserPublic)
def read_me(user: CurrentUser):
    """Get current user info."""
    return UserPublic.model_validate(user)