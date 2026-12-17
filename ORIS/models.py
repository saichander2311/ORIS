from typing import Optional
from datetime import time

from sqlmodel import SQLModel, Field


# =========================================================
# EMPLOYEE MODEL
# =========================================================

class Employee(SQLModel, table=True):

    __tablename__ = "employee"

    emp_id: int = Field(
        primary_key=True
    )

    emp_name: str = Field(
        max_length=100
    )

    designation: str = Field(
        max_length=100
    )

    dept_id: Optional[int] = Field(
        default=None,
        foreign_key="department.dept_id"
    )

    salary: float


# =========================================================
# DEPARTMENT MODEL
# =========================================================

class Department(SQLModel, table=True):

    __tablename__ = "department"

    dept_id: int = Field(
        primary_key=True
    )

    dept_name: str = Field(
        max_length=100
    )

    dept_head: str = Field(
        max_length=100
    )

    hr_head: str = Field(
        max_length=100
    )


# =========================================================
# COMPANY MODEL
# =========================================================

class Company(SQLModel, table=True):

    __tablename__ = "company"

    company_id: int = Field(
        primary_key=True
    )

    company_name: str = Field(
        max_length=150
    )

    ceo_name: str = Field(
        max_length=100
    )

    department_name: str = Field(
        max_length=100
    )

    office_location: str = Field(
        max_length=200
    )

    login_time: Optional[time] = Field(
        default=None
    )

    logout_time: Optional[time] = Field(
        default=None
    )

    company_email: str = Field(
        max_length=150,
        unique=True
    )


# =========================================================
# HR MODEL
# =========================================================

class HR(SQLModel, table=True):

    __tablename__ = "hr"

    hr_id: int = Field(
        primary_key=True
    )

    hr_name: str = Field(
        max_length=100
    )

    designation: str = Field(
        max_length=100
    )

    email: str = Field(
        max_length=150,
        unique=True
    )

    phone: str = Field(
        max_length=10
    )

    dept_id: Optional[int] = Field(
        default=None,
        foreign_key="department.dept_id"
    )
# =========================================================
# USER MODEL
# =========================================================

class User(SQLModel, table=True):

    __tablename__ = "users"

    user_id: Optional[int] = Field(
        default=None,
        primary_key=True
    )

    username: str = Field(
        max_length=100,
        unique=True
    )

    password_hash: str