from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import UserRegister, UserResponse, Token
from app.services.auth_service import register_user, login_user
from app.dependencies.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(data: UserRegister, db: Session = Depends(get_db)):
    """
    Register a new user.
    - Validates email format and uniqueness
    - Hashes password before storing
    - Returns the created user (without password)
    """
    user = register_user(db, data)
    return user


@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Login with email and password.
    - Accepts application/x-www-form-urlencoded
    - Returns a JWT access token on success
    - form_data.username is the email field (OAuth2 standard)
    """
    token = login_user(db, email=form_data.username, password=form_data.password)
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """
    Returns the currently authenticated user's profile.
    - Requires a valid JWT in the Authorization header
    - No DB query needed here — get_current_user already fetched the user
    """
    return current_user