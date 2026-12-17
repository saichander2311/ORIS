from datetime import time

from fastapi import (
    APIRouter,
    HTTPException,
    Depends,
    BackgroundTasks
)

from pydantic import (
    BaseModel,
    Field,
    EmailStr,
    field_validator
)

from sqlalchemy.ext.asyncio import AsyncSession

from db import get_session
from auth import get_current_user
from sql_model import CompanySQLModel
from background_tasks import log_activity

import logging


# =========================================================
# LOGGER
# =========================================================

logger = logging.getLogger(__name__)


# =========================================================
# ROUTER
# =========================================================

router = APIRouter(
    prefix="/companies",
    tags=["Companies"],
    dependencies=[Depends(get_current_user)]
)


# =========================================================
# SQL MODEL
# =========================================================

company_model = CompanySQLModel()


# =========================================================
# COMPANY CREATE MODEL
# =========================================================

class CompanyCreate(BaseModel):

    company_id: int = Field(
        gt=0,
        description="Company ID must be greater than 0"
    )

    company_name: str
    ceo_name: str
    department_name: str
    office_location: str
    login_time: time
    logout_time: time
    company_email: EmailStr

    # =====================================================
    # TEXT VALIDATION
    # =====================================================

    @field_validator(
        "company_name",
        "ceo_name",
        "department_name",
        "office_location"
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
                "Only alphabets and spaces are allowed."
            )

        return value


# =========================================================
# COMPANY UPDATE MODEL
# =========================================================

class CompanyUpdate(BaseModel):

    company_name: str
    ceo_name: str
    department_name: str
    office_location: str
    login_time: time
    logout_time: time
    company_email: EmailStr

    # =====================================================
    # TEXT VALIDATION
    # =====================================================

    @field_validator(
        "company_name",
        "ceo_name",
        "department_name",
        "office_location"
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
                "Only alphabets and spaces are allowed."
            )

        return value


# =========================================================
# GET ALL COMPANIES
# =========================================================

@router.get("/")
async def get_companies(
    session: AsyncSession = Depends(get_session)
):

    logger.info(
        "GET /companies - Fetching all companies"
    )

    companies = await company_model.get_all(
        session
    )

    if not companies:

        logger.info(
            "GET /companies - No company details found"
        )

        return {
            "message": "No company details found."
        }

    logger.info(
        "GET /companies - Successfully fetched companies"
    )

    return {
        "companies": companies
    }


# =========================================================
# GET COMPANY BY ID
# =========================================================

@router.get("/{company_id}")
async def get_company(
    company_id: int,
    session: AsyncSession = Depends(get_session)
):

    logger.info(
        "GET /companies/%s - Fetching company",
        company_id
    )

    if company_id <= 0:

        logger.warning(
            "GET /companies/%s - Invalid company ID",
            company_id
        )

        raise HTTPException(
            status_code=400,
            detail="Company ID must be greater than 0."
        )

    company = await company_model.get_by_id(
        company_id,
        session
    )

    if not company:

        logger.warning(
            "GET /companies/%s - Company not found",
            company_id
        )

        raise HTTPException(
            status_code=404,
            detail="Company record not found."
        )

    logger.info(
        "GET /companies/%s - Company found",
        company_id
    )

    return company
    # -----------------------------------------------------
    # GET COMPANY BY NAME
    # -----------------------------------------------------

    async def get_by_name(
        self,
        company_name: str,
        session: AsyncSession,
        exclude_id: int = None
    ):

        statement = select(Company).where(
            Company.company_name.ilike(company_name)
        )

        if exclude_id is not None:
            statement = statement.where(
                Company.company_id != exclude_id
            )

        result = await session.execute(statement)

        return result.scalar_one_or_none()



# =========================================================
# ADD COMPANY
# =========================================================

@router.post("/")
async def add_company(
    company: CompanyCreate,
    session: AsyncSession = Depends(get_session),
    background_tasks: BackgroundTasks = None
):

    logger.info(
        "POST /companies - Creating company ID=%s",
        company.company_id
    )

    # -----------------------------------------------------
    # CHECK COMPANY ID
    # -----------------------------------------------------

    existing_id = await company_model.get_by_id(
        company.company_id,
        session
    )

    if existing_id:

        logger.warning(
            "POST /companies - Company ID already exists: %s",
            company.company_id
        )

        raise HTTPException(
            status_code=409,
            detail="Company ID already exists."
        )

    # -----------------------------------------------------
    # CHECK COMPANY NAME
    # -----------------------------------------------------

    existing_name = await company_model.get_by_name(
        company.company_name,
        session
    )

    if existing_name:

        logger.warning(
            "POST /companies - Company name already exists: %s",
            company.company_name
        )

        raise HTTPException(
            status_code=409,
            detail="Company name already exists."
        )

    # -----------------------------------------------------
    # CREATE COMPANY
    # -----------------------------------------------------

    from models import Company

    new_company = Company(
        company_id=company.company_id,
        company_name=company.company_name,
        ceo_name=company.ceo_name,
        department_name=company.department_name,
        office_location=company.office_location,
        login_time=company.login_time,
        logout_time=company.logout_time,
        company_email=str(company.company_email)
    )

    created_company = await company_model.create(
        new_company,
        session
    )

    # -----------------------------------------------------
    # BACKGROUND ACTIVITY LOG
    # -----------------------------------------------------

    if background_tasks:
        background_tasks.add_task(
            log_activity,
            f"Company created: "
            f"ID={created_company.company_id}, "
            f"Name={created_company.company_name}"
        )

    logger.info(
        "POST /companies - Company created successfully ID=%s",
        company.company_id
    )

    return {
        "message": "Company added successfully.",
        "company": created_company
    }


# =========================================================
# UPDATE COMPANY
# =========================================================

@router.put("/{company_id}")
async def update_company(
    company_id: int,
    company: CompanyUpdate,
    session: AsyncSession = Depends(get_session),
    background_tasks: BackgroundTasks = None
):

    logger.info(
        "PUT /companies/%s - Updating company",
        company_id
    )

    if company_id <= 0:

        logger.warning(
            "PUT /companies/%s - Invalid company ID",
            company_id
        )

        raise HTTPException(
            status_code=400,
            detail="Company ID must be greater than 0."
        )

    # -----------------------------------------------------
    # CHECK COMPANY EXISTS
    # -----------------------------------------------------

    existing = await company_model.get_by_id(
        company_id,
        session
    )

    if not existing:

        logger.warning(
            "PUT /companies/%s - Company not found",
            company_id
        )

        raise HTTPException(
            status_code=404,
            detail="Company record not found."
        )

    # -----------------------------------------------------
    # CHECK DUPLICATE COMPANY NAME
    # -----------------------------------------------------

    existing_name = await company_model.get_by_name(
        company.company_name,
        session,
        exclude_id=company_id
    )

    if existing_name:

        logger.warning(
            "PUT /companies/%s - Company name already exists",
            company_id
        )

        raise HTTPException(
            status_code=409,
            detail="Company name already exists."
        )

    # -----------------------------------------------------
    # UPDATE COMPANY
    # -----------------------------------------------------

    updated_company = await company_model.update(
        company_id,
        company,
        session
    )

    if not updated_company:

        logger.error(
            "PUT /companies/%s - Update failed",
            company_id
        )

        raise HTTPException(
            status_code=500,
            detail="Company could not be updated."
        )

    # -----------------------------------------------------
    # BACKGROUND ACTIVITY LOG
    # -----------------------------------------------------

    if background_tasks:
        background_tasks.add_task(
            log_activity,
            f"Company updated: "
            f"ID={updated_company.company_id}, "
            f"Name={updated_company.company_name}"
        )

    logger.info(
        "PUT /companies/%s - Company updated successfully",
        company_id
    )

    return {
        "message": "Company updated successfully.",
        "company": updated_company
    }


# =========================================================
# DELETE COMPANY
# =========================================================

@router.delete("/{company_id}")
async def delete_company(
    company_id: int,
    session: AsyncSession = Depends(get_session),
    background_tasks: BackgroundTasks = None
):

    logger.info(
        "DELETE /companies/%s - Deleting company",
        company_id
    )

    if company_id <= 0:

        logger.warning(
            "DELETE /companies/%s - Invalid company ID",
            company_id
        )

        raise HTTPException(
            status_code=400,
            detail="Company ID must be greater than 0."
        )

    # -----------------------------------------------------
    # GET COMPANY
    # -----------------------------------------------------

    existing = await company_model.get_by_id(
        company_id,
        session
    )

    if not existing:

        logger.warning(
            "DELETE /companies/%s - Company not found",
            company_id
        )

        raise HTTPException(
            status_code=404,
            detail="Company record not found."
        )

    company_name = existing.company_name

    # -----------------------------------------------------
    # DELETE COMPANY
    # -----------------------------------------------------

    deleted = await company_model.delete(
        company_id,
        session
    )

    if not deleted:

        logger.error(
            "DELETE /companies/%s - Delete operation failed",
            company_id
        )

        raise HTTPException(
            status_code=500,
            detail="Company could not be deleted."
        )

    # -----------------------------------------------------
    # BACKGROUND ACTIVITY LOG
    # -----------------------------------------------------

    if background_tasks:
        background_tasks.add_task(
            log_activity,
            f"Company deleted: "
            f"ID={company_id}, "
            f"Name={company_name}"
        )

    logger.info(
        "DELETE /companies/%s - Company deleted successfully",
        company_id
    )

    return {
        "message": "Company deleted successfully."
    }
