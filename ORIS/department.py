from fastapi import (
    APIRouter,
    HTTPException,
    Depends,
    BackgroundTasks
)

from pydantic import BaseModel, Field, field_validator
from sqlalchemy.ext.asyncio import AsyncSession

from background_tasks import log_activity
from db import get_session
from auth import get_current_user
from sql_model import DepartmentSQLModel

import logging


# =========================================================
# LOGGER
# =========================================================

logger = logging.getLogger(__name__)


# =========================================================
# ROUTER
# =========================================================

router = APIRouter(
    prefix="/departments",
    tags=["Departments"],
    dependencies=[Depends(get_current_user)]
)


# =========================================================
# SQL MODEL
# =========================================================

department_model = DepartmentSQLModel()


# =========================================================
# PYDANTIC MODEL - CREATE
# =========================================================

class DepartmentCreate(BaseModel):

    dept_id: int = Field(
        gt=0,
        description="Department ID must be greater than 0"
    )

    dept_name: str
    dept_head: str
    hr_head: str

    @field_validator("dept_name")
    @classmethod
    def validate_dept_name(cls, value):

        value = value.strip()

        if not value:
            raise ValueError(
                "Department name cannot be empty."
            )

        if not value.replace(" ", "").isalpha():
            raise ValueError(
                "Department name must contain alphabets only."
            )

        return value

    @field_validator("dept_head")
    @classmethod
    def validate_dept_head(cls, value):

        value = value.strip()

        if not value:
            raise ValueError(
                "Department head cannot be empty."
            )

        if not value.replace(" ", "").isalpha():
            raise ValueError(
                "Department head must contain alphabets only."
            )

        return value

    @field_validator("hr_head")
    @classmethod
    def validate_hr_head(cls, value):

        value = value.strip()

        if not value:
            raise ValueError(
                "HR head cannot be empty."
            )

        if not value.replace(" ", "").isalpha():
            raise ValueError(
                "HR head must contain alphabets only."
            )

        return value


# =========================================================
# PYDANTIC MODEL - UPDATE
# =========================================================

class DepartmentUpdate(BaseModel):

    dept_name: str
    dept_head: str
    hr_head: str

    @field_validator(
        "dept_name",
        "dept_head",
        "hr_head"
    )
    @classmethod
    def validate_text(cls, value):

        value = value.strip()

        if not value:
            raise ValueError(
                "This field cannot be empty."
            )

        if not value.replace(" ", "").isalpha():
            raise ValueError(
                "Only alphabets are allowed."
            )

        return value


# =========================================================
# GET ALL DEPARTMENTS
# =========================================================

@router.get("/")
async def get_departments(
    session: AsyncSession = Depends(get_session)
):

    logger.info(
        "GET /departments - Fetching all departments"
    )

    departments = await department_model.get_all(
        session
    )

    if not departments:

        logger.info(
            "GET /departments - No departments found"
        )

        return {
            "message": "No departments found."
        }

    logger.info(
        "GET /departments - Successfully fetched departments"
    )

    return {
        "departments": departments
    }


# =========================================================
# GET DEPARTMENT BY ID
# =========================================================

@router.get("/{dept_id}")
async def get_department(
    dept_id: int,
    session: AsyncSession = Depends(get_session)
):

    logger.info(
        "GET /departments/%s - Fetching department",
        dept_id
    )

    if dept_id <= 0:

        logger.warning(
            "GET /departments/%s - Invalid department ID",
            dept_id
        )

        raise HTTPException(
            status_code=400,
            detail="Department ID must be greater than 0."
        )

    department = await department_model.get_by_id(
        dept_id,
        session
    )

    if not department:

        logger.warning(
            "GET /departments/%s - Department not found",
            dept_id
        )

        raise HTTPException(
            status_code=404,
            detail="Department not found."
        )

    logger.info(
        "GET /departments/%s - Department found",
        dept_id
    )

    return department


# =========================================================
# ADD DEPARTMENT
# =========================================================

@router.post("/")
async def add_department(
    department: DepartmentCreate,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session)
):

    logger.info(
        "POST /departments - Creating department ID=%s",
        department.dept_id
    )

    # Check duplicate ID
    existing = await department_model.get_by_id(
        department.dept_id,
        session
    )

    if existing:

        logger.warning(
            "POST /departments - Department ID already exists: %s",
            department.dept_id
        )

        raise HTTPException(
            status_code=400,
            detail="Department already exists."
        )

    # Check duplicate department name
    existing_name = await department_model.get_by_name(
        department.dept_name,
        session
    )

    if existing_name:

        logger.warning(
            "POST /departments - Department name already exists: %s",
            department.dept_name
        )

        raise HTTPException(
            status_code=400,
            detail="Department name already exists."
        )

    # Create department
    created_department = await department_model.create(
        department,
        session
    )

    background_tasks.add_task(
        log_activity,
        f"Department created: "
        f"ID={created_department.dept_id}, "
        f"Name={created_department.dept_name}"
    )

    logger.info(
        "POST /departments - Department created successfully ID=%s",
        department.dept_id
    )

    return {
        "message": "Department added successfully",
        "department": created_department
    }


# =========================================================
# UPDATE DEPARTMENT
# =========================================================

@router.put("/{dept_id}")
async def update_department(
    dept_id: int,
    department: DepartmentUpdate,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session)
):

    logger.info(
        "PUT /departments/%s - Updating department",
        dept_id
    )

    if dept_id <= 0:

        logger.warning(
            "PUT /departments/%s - Invalid department ID",
            dept_id
        )

        raise HTTPException(
            status_code=400,
            detail="Department ID must be greater than 0."
        )

    existing = await department_model.get_by_id(
        dept_id,
        session
    )

    if not existing:

        logger.warning(
            "PUT /departments/%s - Department not found",
            dept_id
        )

        raise HTTPException(
            status_code=404,
            detail="Department not found."
        )

    # Check duplicate name
    existing_name = await department_model.get_by_name(
        department.dept_name,
        session,
        exclude_id=dept_id
    )

    if existing_name:

        logger.warning(
            "PUT /departments/%s - Department name already exists",
            dept_id
        )

        raise HTTPException(
            status_code=409,
            detail="Department name already exists."
        )

    updated_department = await department_model.update(
        dept_id,
        department,
        session
    )

    background_tasks.add_task(
        log_activity,
        f"Department updated: "
        f"ID={updated_department.dept_id}, "
        f"Name={updated_department.dept_name}"
    )

    logger.info(
        "PUT /departments/%s - Department updated successfully",
        dept_id
    )

    return {
        "message": "Department updated successfully",
        "department": updated_department
    }


# =========================================================
# DELETE DEPARTMENT
# =========================================================

@router.delete("/{dept_id}")
async def delete_department(
    dept_id: int,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session)
):

    logger.info(
        "DELETE /departments/%s - Deleting department",
        dept_id
    )

    if dept_id <= 0:

        logger.warning(
            "DELETE /departments/%s - Invalid department ID",
            dept_id
        )

        raise HTTPException(
            status_code=400,
            detail="Department ID must be greater than 0."
        )

    department = await department_model.get_by_id(
        dept_id,
        session
    )

    if not department:

        logger.warning(
            "DELETE /departments/%s - Department not found",
            dept_id
        )

        raise HTTPException(
            status_code=404,
            detail="Department not found."
        )

    department_name = department.dept_name

    deleted = await department_model.delete(
        dept_id,
        session
    )

    if not deleted:

        logger.error(
            "DELETE /departments/%s - Delete operation failed",
            dept_id
        )

        raise HTTPException(
            status_code=500,
            detail="Department could not be deleted."
        )

    background_tasks.add_task(
        log_activity,
        f"Department deleted: "
        f"ID={dept_id}, "
        f"Name={department_name}"
    )

    logger.info(
        "DELETE /departments/%s - Department deleted successfully",
        dept_id
    )

    return {
        "message": "Department deleted successfully"
    }
