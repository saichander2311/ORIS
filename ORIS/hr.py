from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field, EmailStr, field_validator
from sqlalchemy.ext.asyncio import AsyncSession
import logging

from db import get_session
from models import HR
from auth import get_current_user
from background_tasks import log_activity
from sql_model import HRSQLModel


# =========================================================
# LOGGER
# =========================================================

logger = logging.getLogger(__name__)


# =========================================================
# SQL MODEL
# =========================================================

hr_model = HRSQLModel()


# =========================================================
# ROUTER
# =========================================================

router = APIRouter(
    prefix="/hr",
    tags=["HR"],
    dependencies=[Depends(get_current_user)]
)


# =========================================================
# HR CREATE MODEL
# =========================================================

class HRCreate(BaseModel):

    hr_id: int = Field(
        gt=0,
        description="HR ID must be greater than 0"
    )

    hr_name: str
    designation: str
    email: EmailStr
    phone: str

    dept_id: int = Field(
        gt=0,
        description="Department ID must be greater than 0"
    )

    # =====================================================
    # TEXT VALIDATION
    # =====================================================

    @field_validator("hr_name", "designation")
    @classmethod
    def validate_text(cls, value):

        value = value.strip()

        if not value:
            raise ValueError(
                "This field cannot be empty."
            )

        if not value.replace(" ", "").isalpha():
            raise ValueError(
                "Only alphabets and spaces are allowed."
            )

        return value

    # =====================================================
    # PHONE VALIDATION
    # =====================================================

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):

        value = value.strip()

        if not value.isdigit():
            raise ValueError(
                "Phone number must contain digits only."
            )

        if len(value) != 10:
            raise ValueError(
                "Phone number must contain exactly 10 digits."
            )

        return value


# =========================================================
# HR UPDATE MODEL
# =========================================================

class HRUpdate(BaseModel):

    hr_name: str
    designation: str
    email: EmailStr
    phone: str

    dept_id: int = Field(
        gt=0,
        description="Department ID must be greater than 0"
    )

    # =====================================================
    # TEXT VALIDATION
    # =====================================================

    @field_validator("hr_name", "designation")
    @classmethod
    def validate_text(cls, value):

        value = value.strip()

        if not value:
            raise ValueError(
                "This field cannot be empty."
            )

        if not value.replace(" ", "").isalpha():
            raise ValueError(
                "Only alphabets and spaces are allowed."
            )

        return value

    # =====================================================
    # PHONE VALIDATION
    # =====================================================

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):

        value = value.strip()

        if not value.isdigit():
            raise ValueError(
                "Phone number must contain digits only."
            )

        if len(value) != 10:
            raise ValueError(
                "Phone number must contain exactly 10 digits."
            )

        return value


# =========================================================
# GET ALL HR
# =========================================================

@router.get("/")
async def get_all_hr(
    session: AsyncSession = Depends(get_session)
):

    logger.info("GET /hr - Fetching all HR records")

    try:

        hr_list = await hr_model.get_all(session)

        if not hr_list:

            logger.info("GET /hr - No HR records found")

            return {
                "message": "No HR details found."
            }

        logger.info(
            "GET /hr - %s HR records found",
            len(hr_list)
        )

        return {
            "hr": hr_list
        }

    except Exception:

        logger.exception(
            "GET /hr - Failed to fetch HR records"
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to fetch HR records."
        )


# =========================================================
# GET HR BY ID
# =========================================================

@router.get("/{hr_id}")
async def get_hr(
    hr_id: int,
    session: AsyncSession = Depends(get_session)
):

    logger.info(
        "GET /hr/%s - Fetching HR record",
        hr_id
    )

    if hr_id <= 0:

        logger.warning(
            "GET /hr/%s - Invalid HR ID",
            hr_id
        )

        raise HTTPException(
            status_code=400,
            detail="HR ID must be greater than 0."
        )

    try:

        hr = await hr_model.get_by_id(
            hr_id,
            session
        )

        if not hr:

            logger.warning(
                "GET /hr/%s - HR record not found",
                hr_id
            )

            raise HTTPException(
                status_code=404,
                detail="HR record not found."
            )

        logger.info(
            "GET /hr/%s - HR record found",
            hr_id
        )

        return hr

    except HTTPException:
        raise

    except Exception:

        logger.exception(
            "GET /hr/%s - Failed to fetch HR record",
            hr_id
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to fetch HR record."
        )


# =========================================================
# ADD HR
# =========================================================

@router.post("/")
async def add_hr(
    hr: HRCreate,
    session: AsyncSession = Depends(get_session),
    background_tasks: BackgroundTasks = None
):

    logger.info(
        "POST /hr - Creating HR ID=%s",
        hr.hr_id
    )

    try:

        # -------------------------------------------------
        # CHECK HR ID
        # -------------------------------------------------

        existing_id = await hr_model.get_by_id(
            hr.hr_id,
            session
        )

        if existing_id:

            logger.warning(
                "POST /hr - HR ID %s already exists",
                hr.hr_id
            )

            raise HTTPException(
                status_code=409,
                detail="HR ID already exists."
            )

        # -------------------------------------------------
        # CHECK EMAIL
        # -------------------------------------------------

        existing_email = await hr_model.get_by_email(
            str(hr.email),
            session
        )

        if existing_email:

            logger.warning(
                "POST /hr - Email already exists: %s",
                hr.email
            )

            raise HTTPException(
                status_code=409,
                detail="Email already exists."
            )

        # -------------------------------------------------
        # CHECK DEPARTMENT
        # -------------------------------------------------

        department_exists = await hr_model.department_exists(
            hr.dept_id,
            session
        )

        if not department_exists:

            logger.warning(
                "POST /hr - Department %s not found",
                hr.dept_id
            )

            raise HTTPException(
                status_code=404,
                detail="Department not found."
            )

        # -------------------------------------------------
        # CREATE ORM OBJECT
        # -------------------------------------------------

        new_hr = HR(
            hr_id=hr.hr_id,
            hr_name=hr.hr_name,
            designation=hr.designation,
            email=str(hr.email),
            phone=hr.phone,
            dept_id=hr.dept_id
        )

        # -------------------------------------------------
        # CREATE USING SQL MODEL
        # -------------------------------------------------

        new_hr = await hr_model.create(
            new_hr,
            session
        )

        # -------------------------------------------------
        # BACKGROUND ACTIVITY LOG
        # -------------------------------------------------

        if background_tasks:

            background_tasks.add_task(
                log_activity,
                f"HR created: ID={new_hr.hr_id}, "
                f"Name={new_hr.hr_name}"
            )

        logger.info(
            "POST /hr - HR ID=%s created successfully",
            new_hr.hr_id
        )

        return {
            "message": "HR added successfully.",
            "hr": new_hr
        }

    except HTTPException:
        raise

    except Exception:

        logger.exception(
            "POST /hr - Failed to create HR ID=%s",
            hr.hr_id
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to create HR record."
        )


# =========================================================
# UPDATE HR
# =========================================================

@router.put("/{hr_id}")
async def update_hr(
    hr_id: int,
    hr: HRUpdate,
    session: AsyncSession = Depends(get_session),
    background_tasks: BackgroundTasks = None
):

    logger.info(
        "PUT /hr/%s - Updating HR record",
        hr_id
    )

    if hr_id <= 0:

        logger.warning(
            "PUT /hr/%s - Invalid HR ID",
            hr_id
        )

        raise HTTPException(
            status_code=400,
            detail="HR ID must be greater than 0."
        )

    try:

        # -------------------------------------------------
        # CHECK HR EXISTS
        # -------------------------------------------------

        existing = await hr_model.get_by_id(
            hr_id,
            session
        )

        if not existing:

            logger.warning(
                "PUT /hr/%s - HR record not found",
                hr_id
            )

            raise HTTPException(
                status_code=404,
                detail="HR record not found."
            )

        # -------------------------------------------------
        # CHECK DUPLICATE EMAIL
        # -------------------------------------------------

        existing_email = await hr_model.get_by_email(
            str(hr.email),
            session,
            exclude_id=hr_id
        )

        if existing_email:

            logger.warning(
                "PUT /hr/%s - Email already exists: %s",
                hr_id,
                hr.email
            )

            raise HTTPException(
                status_code=409,
                detail="Email already exists."
            )

        # -------------------------------------------------
        # CHECK DEPARTMENT
        # -------------------------------------------------

        department_exists = await hr_model.department_exists(
            hr.dept_id,
            session
        )

        if not department_exists:

            logger.warning(
                "PUT /hr/%s - Department %s not found",
                hr_id,
                hr.dept_id
            )

            raise HTTPException(
                status_code=404,
                detail="Department not found."
            )

        # -------------------------------------------------
        # CREATE UPDATED ORM OBJECT
        # -------------------------------------------------

        updated_hr = HR(
            hr_id=hr_id,
            hr_name=hr.hr_name,
            designation=hr.designation,
            email=str(hr.email),
            phone=hr.phone,
            dept_id=hr.dept_id
        )

        # -------------------------------------------------
        # UPDATE USING SQL MODEL
        # -------------------------------------------------

        updated_hr = await hr_model.update(
            hr_id,
            updated_hr,
            session
        )

        # -------------------------------------------------
        # BACKGROUND ACTIVITY LOG
        # -------------------------------------------------

        if background_tasks:

            background_tasks.add_task(
                log_activity,
                f"HR updated: ID={updated_hr.hr_id}, "
                f"Name={updated_hr.hr_name}"
            )

        logger.info(
            "PUT /hr/%s - HR updated successfully",
            hr_id
        )

        return {
            "message": "HR updated successfully.",
            "hr": updated_hr
        }

    except HTTPException:
        raise

    except Exception:

        logger.exception(
            "PUT /hr/%s - Failed to update HR",
            hr_id
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to update HR record."
        )


# =========================================================
# DELETE HR
# =========================================================

@router.delete("/{hr_id}")
async def delete_hr(
    hr_id: int,
    session: AsyncSession = Depends(get_session),
    background_tasks: BackgroundTasks = None
):

    logger.info(
        "DELETE /hr/%s - Deleting HR record",
        hr_id
    )

    if hr_id <= 0:

        logger.warning(
            "DELETE /hr/%s - Invalid HR ID",
            hr_id
        )

        raise HTTPException(
            status_code=400,
            detail="HR ID must be greater than 0."
        )

    try:

        # -------------------------------------------------
        # GET HR USING SQL MODEL
        # -------------------------------------------------

        existing = await hr_model.get_by_id(
            hr_id,
            session
        )

        if not existing:

            logger.warning(
                "DELETE /hr/%s - HR record not found",
                hr_id
            )

            raise HTTPException(
                status_code=404,
                detail="HR record not found."
            )

        # Save name before deleting
        hr_name = existing.hr_name

        # -------------------------------------------------
        # DELETE USING SQL MODEL
        # -------------------------------------------------

        await hr_model.delete(
            hr_id,
            session
        )

        # -------------------------------------------------
        # BACKGROUND ACTIVITY LOG
        # -------------------------------------------------

        if background_tasks:

            background_tasks.add_task(
                log_activity,
                f"HR deleted: ID={hr_id}, "
                f"Name={hr_name}"
            )

        logger.info(
            "DELETE /hr/%s - HR deleted successfully",
            hr_id
        )

        return {
            "message": "HR deleted successfully."
        }

    except HTTPException:
        raise

    except Exception:

        logger.exception(
            "DELETE /hr/%s - Failed to delete HR",
            hr_id
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to delete HR record."
        )
