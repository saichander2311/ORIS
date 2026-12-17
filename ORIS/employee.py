from fastapi import (
    APIRouter,
    Depends,
    BackgroundTasks
)

from sqlalchemy.ext.asyncio import AsyncSession

import logging

from models import Employee
from auth import get_current_user
from db import get_session
from sql_model import EmployeeSQLModel
from background_tasks import log_activity


# =========================================================
# LOGGER
# =========================================================

logger = logging.getLogger(__name__)


# =========================================================
# EMPLOYEE ROUTER
# =========================================================

router = APIRouter(
    prefix="/employees",
    tags=["Employees"],
    dependencies=[Depends(get_current_user)]
)


# =========================================================
# SQL MODEL
# =========================================================

employee_model = EmployeeSQLModel()


# =========================================================
# GET ALL EMPLOYEES
# =========================================================

@router.get("/")
async def get_employees(
    session: AsyncSession = Depends(get_session)
):

    logger.info(
        "GET /employees - Fetching all employees"
    )

    employees = await employee_model.get_all(
        session
    )

    logger.info(
        "GET /employees - Successfully fetched employees"
    )

    return {
        "message": "Employee list",
        "employees": employees
    }


# =========================================================
# ADD EMPLOYEE
# =========================================================

@router.post("/")
async def add_employee(
    employee: Employee,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session)
):

    logger.info(
        "POST /employees - Creating employee ID=%s",
        employee.emp_id
    )

    existing = await employee_model.get_by_id(
        employee.emp_id,
        session
    )

    if existing:

        logger.warning(
            "POST /employees - Employee already exists ID=%s",
            employee.emp_id
        )

        return {
            "message": "Employee already exists."
        }

    created_employee = await employee_model.create(
        employee,
        session
    )

    background_tasks.add_task(
        log_activity,
        f"Employee created: ID={employee.emp_id}, "
        f"Name={employee.emp_name}"
    )

    logger.info(
        "POST /employees - Employee created successfully ID=%s",
        employee.emp_id
    )

    return {
        "message": "Employee added successfully",
        "employee": created_employee
    }


# =========================================================
# GET EMPLOYEE BY ID
# =========================================================

@router.get("/{emp_id}")
async def get_employee(
    emp_id: int,
    session: AsyncSession = Depends(get_session)
):

    logger.info(
        "GET /employees/%s - Fetching employee",
        emp_id
    )

    employee = await employee_model.get_by_id(
        emp_id,
        session
    )

    if not employee:

        logger.warning(
            "GET /employees/%s - Employee not found",
            emp_id
        )

        return {
            "message": "Employee not found"
        }

    logger.info(
        "GET /employees/%s - Employee found",
        emp_id
    )

    return employee


# =========================================================
# UPDATE EMPLOYEE
# =========================================================

@router.put("/{emp_id}")
async def update_employee(
    emp_id: int,
    employee_data: Employee,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session)
):

    logger.info(
        "PUT /employees/%s - Updating employee",
        emp_id
    )

    updated_employee = await employee_model.update(
        emp_id,
        employee_data,
        session
    )

    if not updated_employee:

        logger.warning(
            "PUT /employees/%s - Employee not found",
            emp_id
        )

        return {
            "message": "Employee not found."
        }

    background_tasks.add_task(
        log_activity,
        f"Employee updated: ID={emp_id}, "
        f"Name={updated_employee.emp_name}"
    )

    logger.info(
        "PUT /employees/%s - Employee updated successfully",
        emp_id
    )

    return {
        "message": "Employee updated successfully",
        "employee": updated_employee
    }


# =========================================================
# DELETE EMPLOYEE
# =========================================================

@router.delete("/{emp_id}")
async def delete_employee(
    emp_id: int,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session)
):

    logger.info(
        "DELETE /employees/%s - Deleting employee",
        emp_id
    )

    employee = await employee_model.get_by_id(
        emp_id,
        session
    )

    if not employee:

        logger.warning(
            "DELETE /employees/%s - Employee not found",
            emp_id
        )

        return {
            "message": "Employee not found"
        }

    employee_name = employee.emp_name

    deleted = await employee_model.delete(
        emp_id,
        session
    )

    if not deleted:

        logger.error
