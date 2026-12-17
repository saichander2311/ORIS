
import os

from dotenv import load_dotenv

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
)

from sqlalchemy.orm import sessionmaker

from sqlmodel import SQLModel


# =========================================================
# LOAD ENVIRONMENT VARIABLES
# =========================================================

load_dotenv()


# =========================================================
# GET DATABASE URL
# =========================================================

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError(
        "DATABASE_URL is not set in .env"
    )


# =========================================================
# VALIDATE DATABASE URL
# =========================================================

if not (
    DATABASE_URL.startswith("postgresql://")
    or DATABASE_URL.startswith("postgres://")
    or DATABASE_URL.startswith("postgresql+asyncpg://")
):
    raise ValueError(
        "Invalid DATABASE_URL. It must start with "
        "postgresql://, postgres://, or "
        "postgresql+asyncpg://"
    )


# =========================================================
# CONVERT DATABASE URL TO ASYNC URL
# =========================================================

if DATABASE_URL.startswith("postgresql://"):

    DATABASE_URL = DATABASE_URL.replace(
        "postgresql://",
        "postgresql+asyncpg://",
        1
    )

elif DATABASE_URL.startswith("postgres://"):

    DATABASE_URL = DATABASE_URL.replace(
        "postgres://",
        "postgresql+asyncpg://",
        1
    )


# =========================================================
# CREATE ASYNC DATABASE ENGINE
# =========================================================

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
)


# =========================================================
# CREATE ASYNC SESSION FACTORY
# =========================================================

AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# =========================================================
# FASTAPI DATABASE SESSION DEPENDENCY
# =========================================================

async def get_session():

    async with AsyncSessionLocal() as session:

        yield session


# =========================================================
# INITIALIZE DATABASE
# =========================================================

async def init_db():

    async with engine.begin() as connection:

        await connection.run_sync(
            SQLModel.metadata.create_all
        )


# =========================================================
# CLOSE DATABASE
# =========================================================

async def close_db():

    await engine.dispose()
