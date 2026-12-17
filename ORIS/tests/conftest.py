import os
import sys

from pathlib import Path

import pytest
import pytest_asyncio

from dotenv import load_dotenv
from fastapi.testclient import TestClient

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
)

from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from sqlmodel import SQLModel


ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

load_dotenv()

os.environ["TESTING"] = "1"

import db
import models


TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise ValueError(
        "TEST_DATABASE_URL is not set in .env"
    )


test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    poolclass=NullPool,
)


TestSessionLocal = sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@pytest_asyncio.fixture(
    scope="session",
    autouse=True
)
async def setup_test_database():

    async with test_engine.begin() as connection:

        await connection.run_sync(
            SQLModel.metadata.create_all
        )

    yield

    await test_engine.dispose()


@pytest_asyncio.fixture
async def test_user():

    from sqlmodel import select

    from models import User
    from auth import pwd_context

    async with TestSessionLocal() as session:

        result = await session.execute(
            select(User).where(
                User.username == "testuser"
            )
        )

        user = result.scalar_one_or_none()

        if user is None:

            user = User(
                username="testuser",
                password_hash=pwd_context.hash(
                    "testpassword"
                )
            )

            session.add(user)

            await session.commit()

            await session.refresh(user)

        yield user


@pytest.fixture
def client():

    from main import app

    async def override_get_session():

        async with TestSessionLocal() as session:

            yield session

    app.dependency_overrides[
        db.get_session
    ] = override_get_session

    with TestClient(
        app,
        raise_server_exceptions=False
    ) as test_client:

        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers(client, test_user):

    response = client.post(
        "/auth/login",
        data={
            "username": "testuser",
            "password": "testpassword"
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }