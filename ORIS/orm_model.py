from datetime import time
from typing import Optional

from sqlmodel import SQLModel, Field


# ============================================================
# DEPARTMENT
# ============================================================

class Department(SQLModel, table=True):

    __tablename__ = "department"

    dept_id: Optional[int] = Field(
        default=None,
        primary_key=True
    )

    dept_name: str

    dept_head: str

    hr_head: str


# ============================================================
# EMPLOYEE
# ============================================================

class Employee(SQLModel, table=True):

    __tablename__ = "employee"

    emp_id: Optional[int] = Field(
        default=None,
        primary_key=True
    )

    emp_name: str

    designation: str

    dept_id: Optional[int] = Field(
        default=None,
        foreign_key="department.dept_id"
    )

    salary: float


# ============================================================
# COMPANY
# ============================================================

class Company(SQLModel, table=True):

    __tablename__ = "company"

    company_id: Optional[int] = Field(
        default=None,
        primary_key=True
    )

    company_name: str

    ceo_name: str

    department_name: str

    office_location: str

    login_time: time

    logout_time: time

    company_email: str


# ============================================================
# HR
# ============================================================

class HR(SQLModel, table=True):

    __tablename__ = "hr"

    hr_id: Optional[int] = Field(
        default=None,
        primary_key=True
    )

    hr_name: str

    designation: str

    email: str

    phone: str

    dept_id: Optional[int] = Field(
        default=None,
        foreign_key="department.dept_id"
    )