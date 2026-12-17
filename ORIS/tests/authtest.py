from datetime import datetime, timedelta, timezone

from jose import jwt

from auth import (
    SECRET_KEY,
    ALGORITHM,
)


def test_login_with_invalid_username(client):

    response = client.post(
        "/auth/login",
        data={
            "username": "non_existing_user",
            "password": "wrongpassword"
        }
    )

    assert response.status_code == 401

    data = response.json()

    assert data["detail"] == (
        "Invalid username or password"
    )


def test_login_with_invalid_password(
    client,
    test_user
):

    response = client.post(
        "/auth/login",
        data={
            "username": "testuser",
            "password": "wrongpassword"
        }
    )

    assert response.status_code == 401

    data = response.json()

    assert data["detail"] == (
        "Invalid username or password"
    )


def test_login_with_missing_username(client):

    response = client.post(
        "/auth/login",
        data={
            "password": "testpassword"
        }
    )

    assert response.status_code == 422


def test_login_with_missing_password(client):

    response = client.post(
        "/auth/login",
        data={
            "username": "testuser"
        }
    )

    assert response.status_code == 422


def test_login_success(
    client,
    test_user
):

    response = client.post(
        "/auth/login",
        data={
            "username": "testuser",
            "password": "testpassword"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data

    assert data["token_type"] == "bearer"


def test_valid_jwt():

    expire = datetime.now(
        timezone.utc
    ) + timedelta(
        minutes=60
    )

    token_data = {
        "sub": "testuser",
        "exp": expire
    }

    token = jwt.encode(
        token_data,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    from auth import get_current_user

    username = get_current_user(token)

    assert username == "testuser"


def test_invalid_jwt():

    from auth import get_current_user
    from fastapi import HTTPException

    invalid_token = "this-is-an-invalid-token"

    try:

        get_current_user(invalid_token)

        assert False

    except HTTPException as exc:

        assert exc.status_code == 401

        assert exc.detail == (
            "Invalid or expired token"
        )


def test_expired_jwt():

    from auth import get_current_user
    from fastapi import HTTPException

    expire = datetime.now(
        timezone.utc
    ) - timedelta(
        minutes=1
    )

    token_data = {
        "sub": "testuser",
        "exp": expire
    }

    expired_token = jwt.encode(
        token_data,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    try:

        get_current_user(expired_token)

        assert False

    except HTTPException as exc:

        assert exc.status_code == 401

        assert exc.detail == (
            "Invalid or expired token"
        )