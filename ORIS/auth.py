from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import (
    OAuth2PasswordBearer,
    OAuth2PasswordRequestForm
)
from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta, timezone
from pydantic import BaseModel

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from db import get_session
from models import User


# =========================================================
# ROUTER
# =========================================================

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# =========================================================
# PASSWORD HASHING
# =========================================================

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


# =========================================================
# JWT SETTINGS
# =========================================================

SECRET_KEY = "my-secret-key"

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 60


# =========================================================
# OAUTH2
# =========================================================

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)


# =========================================================
# REGISTER REQUEST
# =========================================================

class RegisterRequest(BaseModel):

    username: str
    password: str


# =========================================================
# REGISTER
# =========================================================

@router.post("/register")
async def register(
    data: RegisterRequest,
    session: AsyncSession = Depends(get_session)
):

    try:

        # -------------------------------------------------
        # Check whether username already exists
        # -------------------------------------------------

        result = await session.execute(
            select(User).where(
                User.username == data.username
            )
        )

        existing_user = result.scalar_one_or_none()

        if existing_user:

            raise HTTPException(
                status_code=400,
                detail="Username already exists"
            )

        # -------------------------------------------------
        # Hash password
        # -------------------------------------------------

        hashed_password = pwd_context.hash(
            data.password
        )

        # -------------------------------------------------
        # Create new user
        # -------------------------------------------------

        new_user = User(
            username=data.username,
            password_hash=hashed_password
        )

        # -------------------------------------------------
        # Save user
        # -------------------------------------------------

        session.add(new_user)

        await session.commit()

        await session.refresh(new_user)

        # -------------------------------------------------
        # Response
        # -------------------------------------------------

        return {
            "message": "User registered successfully",
            "username": new_user.username
        }

    except HTTPException:
        raise

    except Exception as e:

        await session.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =========================================================
# LOGIN
# =========================================================

@router.post("/login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_session)
):

    username = form_data.username
    password = form_data.password

    try:

        # -------------------------------------------------
        # Find user using SQLModel ORM
        # -------------------------------------------------

        result = await session.execute(
            select(User).where(
                User.username == username
            )
        )

        user = result.scalar_one_or_none()

        # -------------------------------------------------
        # User not found
        # -------------------------------------------------

        if not user:

            raise HTTPException(
                status_code=401,
                detail="Invalid username or password"
            )

        # -------------------------------------------------
        # Verify password
        # -------------------------------------------------

        if not pwd_context.verify(
            password,
            user.password_hash
        ):

            raise HTTPException(
                status_code=401,
                detail="Invalid username or password"
            )

        # -------------------------------------------------
        # Create JWT token
        # -------------------------------------------------

        expire = datetime.now(
            timezone.utc
        ) + timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )

        token_data = {
            "sub": user.username,
            "exp": expire
        }

        access_token = jwt.encode(
            token_data,
            SECRET_KEY,
            algorithm=ALGORITHM
        )

        return {
            "access_token": access_token,
            "token_type": "bearer"
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =========================================================
# GET CURRENT USER
# =========================================================

def get_current_user(
    token: str = Depends(oauth2_scheme)
):

    try:

        # -------------------------------------------------
        # Decode JWT
        # -------------------------------------------------

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        # -------------------------------------------------
        # Get username
        # -------------------------------------------------

        username = payload.get("sub")

        if username is None:

            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        return username

    except HTTPException:
        raise

    except Exception:

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )