from datetime import datetime, timedelta, timezone
from jose import jwt
import bcrypt
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.config import settings
from app.models.user import User, RoleEnum
from app.schemas.user import UserRegister



# ─── Password Helpers ─────────────────────────────────────────────────────────

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))


# ─── JWT Helpers ──────────────────────────────────────────────────────────────

def create_access_token(user_id: int, role: RoleEnum) -> str:
    """
    Creates a signed JWT token with:
    - sub: user id
    - role: user's role
    - exp: expiration time
    """
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "role": role.value,
        "exp": expire
    }

    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


# ─── Auth Operations ──────────────────────────────────────────────────────────

def register_user(db: Session, data: UserRegister) -> User:
    """
    Creates a new user after checking for duplicate email/username.
    Raises 400 if email or username already exists.
    """
    # Check for existing email
    existing_email = db.query(User).filter(User.email == data.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Check for existing username
    existing_username = db.query(User).filter(User.username == data.username).first()
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )

    # Create new user with hashed password
    new_user = User(
        email=data.email,
        username=data.username,
        hashed_password=hash_password(data.password),
        role=data.role
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)  # Refreshes the object to get the auto-generated id

    return new_user


def login_user(db: Session, email: str, password: str) -> str:
    """
    Validates credentials and returns a JWT token.
    Raises 401 if email not found or password is wrong.
    """
    # Find user by email
    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return create_access_token(user_id=user.id, role=user.role)