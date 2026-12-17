from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from models import (
    Employee,
    Department,
    Company,
    HR,
    User
)


# =========================================================
# EMPLOYEE SQL MODEL
# =========================================================

class EmployeeSQLModel:

    # -----------------------------------------------------
    # CHECK EMPLOYEE EXISTS
    # -----------------------------------------------------

    async def exists(
        self,
        emp_id: int,
        session: AsyncSession
    ):

        employee = await session.get(
            Employee,
            emp_id
        )

        return employee is not None


    # -----------------------------------------------------
    # GET ALL EMPLOYEES
    # -----------------------------------------------------

    async def get_all(
        self,
        session: AsyncSession
    ):

        result = await session.execute(
            select(Employee)
        )

        return result.scalars().all()


    # -----------------------------------------------------
    # GET EMPLOYEE BY ID
    # -----------------------------------------------------

    async def get_by_id(
        self,
        emp_id: int,
        session: AsyncSession
    ):

        return await session.get(
            Employee,
            emp_id
        )


    # -----------------------------------------------------
    # CREATE EMPLOYEE
    # -----------------------------------------------------

    async def create(
        self,
        employee: Employee,
        session: AsyncSession
    ):

        session.add(employee)

        await session.commit()

        await session.refresh(employee)

        return employee


    # -----------------------------------------------------
    # UPDATE EMPLOYEE
    # -----------------------------------------------------

    async def update(
        self,
        emp_id: int,
        employee_data: Employee,
        session: AsyncSession
    ):

        existing = await session.get(
            Employee,
            emp_id
        )

        if not existing:
            return None

        existing.emp_name = employee_data.emp_name
        existing.designation = employee_data.designation
        existing.dept_id = employee_data.dept_id
        existing.salary = employee_data.salary

        await session.commit()

        await session.refresh(existing)

        return existing


    # -----------------------------------------------------
    # DELETE EMPLOYEE
    # -----------------------------------------------------

    async def delete(
        self,
        emp_id: int,
        session: AsyncSession
    ):

        employee = await session.get(
            Employee,
            emp_id
        )

        if not employee:
            return False

        await session.delete(employee)

        await session.commit()

        return True


# =========================================================
# DEPARTMENT SQL MODEL
# =========================================================

class DepartmentSQLModel:

    # -----------------------------------------------------
    # CHECK DEPARTMENT EXISTS
    # -----------------------------------------------------

    async def exists(
        self,
        dept_id: int,
        session: AsyncSession
    ):

        department = await session.get(
            Department,
            dept_id
        )

        return department is not None


    # -----------------------------------------------------
    # GET ALL DEPARTMENTS
    # -----------------------------------------------------

    async def get_all(
        self,
        session: AsyncSession
    ):

        result = await session.execute(
            select(Department)
        )

        return result.scalars().all()


    # -----------------------------------------------------
    # GET DEPARTMENT BY ID
    # -----------------------------------------------------

    async def get_by_id(
        self,
        dept_id: int,
        session: AsyncSession
    ):

        return await session.get(
            Department,
            dept_id
        )


    # -----------------------------------------------------
    # GET DEPARTMENT BY NAME
    # -----------------------------------------------------

    async def get_by_name(
        self,
        dept_name: str,
        session: AsyncSession,
        exclude_id: int = None
    ):

        statement = select(Department).where(
            Department.dept_name.ilike(dept_name)
        )

        if exclude_id is not None:

            statement = statement.where(
                Department.dept_id != exclude_id
            )

        result = await session.execute(statement)

        return result.scalar_one_or_none()


    # -----------------------------------------------------
    # CREATE DEPARTMENT
    # -----------------------------------------------------

    async def create(
        self,
        department_data,
        session: AsyncSession
    ):

        department = Department(
            dept_id=department_data.dept_id,
            dept_name=department_data.dept_name,
            dept_head=department_data.dept_head,
            hr_head=department_data.hr_head
        )

        session.add(department)

        await session.commit()

        await session.refresh(department)

        return department


    # -----------------------------------------------------
    # UPDATE DEPARTMENT
    # -----------------------------------------------------

    async def update(
        self,
        dept_id: int,
        department_data,
        session: AsyncSession
    ):

        existing = await session.get(
            Department,
            dept_id
        )

        if not existing:
            return None

        existing.dept_name = department_data.dept_name
        existing.dept_head = department_data.dept_head
        existing.hr_head = department_data.hr_head

        await session.commit()

        await session.refresh(existing)

        return existing


    # -----------------------------------------------------
    # DELETE DEPARTMENT
    # -----------------------------------------------------

    async def delete(
        self,
        dept_id: int,
        session: AsyncSession
    ):

        department = await session.get(
            Department,
            dept_id
        )

        if not department:
            return False

        await session.delete(department)

        await session.commit()

        return True


# =========================================================
# COMPANY SQL MODEL
# =========================================================

class CompanySQLModel:

    # -----------------------------------------------------
    # CHECK COMPANY EXISTS
    # -----------------------------------------------------

    async def exists(
        self,
        company_id: int,
        session: AsyncSession
    ):

        company = await session.get(
            Company,
            company_id
        )

        return company is not None


    # -----------------------------------------------------
    # GET ALL COMPANIES
    # -----------------------------------------------------

    async def get_all(
        self,
        session: AsyncSession
    ):

        result = await session.execute(
            select(Company)
        )

        return result.scalars().all()


    # -----------------------------------------------------
    # GET COMPANY BY ID
    # -----------------------------------------------------

    async def get_by_id(
        self,
        company_id: int,
        session: AsyncSession
    ):

        return await session.get(
            Company,
            company_id
        )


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


    # -----------------------------------------------------
    # CREATE COMPANY
    # -----------------------------------------------------

    async def create(
        self,
        company: Company,
        session: AsyncSession
    ):

        session.add(company)

        await session.commit()

        await session.refresh(company)

        return company


    # -----------------------------------------------------
    # UPDATE COMPANY
    # -----------------------------------------------------

    async def update(
        self,
        company_id: int,
        company_data: Company,
        session: AsyncSession
    ):

        existing = await session.get(
            Company,
            company_id
        )

        if not existing:
            return None

        existing.company_name = company_data.company_name
        existing.ceo_name = company_data.ceo_name

        existing.department_name = (
            company_data.department_name
        )

        existing.office_location = (
            company_data.office_location
        )

        existing.login_time = company_data.login_time
        existing.logout_time = company_data.logout_time

        existing.company_email = (
            company_data.company_email
        )

        await session.commit()

        await session.refresh(existing)

        return existing


    # -----------------------------------------------------
    # DELETE COMPANY
    # -----------------------------------------------------

    async def delete(
        self,
        company_id: int,
        session: AsyncSession
    ):

        company = await session.get(
            Company,
            company_id
        )

        if not company:
            return False

        await session.delete(company)

        await session.commit()

        return True


# =========================================================
# HR SQL MODEL
# =========================================================

class HRSQLModel:

    # -----------------------------------------------------
    # CHECK HR EXISTS
    # -----------------------------------------------------

    async def exists(
        self,
        hr_id: int,
        session: AsyncSession
    ):

        hr = await session.get(
            HR,
            hr_id
        )

        return hr is not None


    # -----------------------------------------------------
    # GET ALL HR RECORDS
    # -----------------------------------------------------

    async def get_all(
        self,
        session: AsyncSession
    ):

        result = await session.execute(
            select(HR)
        )

        return result.scalars().all()


    # -----------------------------------------------------
    # GET HR BY ID
    # -----------------------------------------------------

    async def get_by_id(
        self,
        hr_id: int,
        session: AsyncSession
    ):

        return await session.get(
            HR,
            hr_id
        )


    # -----------------------------------------------------
    # GET HR BY EMAIL
    # -----------------------------------------------------

    async def get_by_email(
        self,
        email: str,
        session: AsyncSession,
        exclude_id: int = None
    ):

        statement = select(HR).where(
            HR.email.ilike(email)
        )

        if exclude_id is not None:

            statement = statement.where(
                HR.hr_id != exclude_id
            )

        result = await session.execute(statement)

        return result.scalar_one_or_none()


    # -----------------------------------------------------
    # CHECK DEPARTMENT EXISTS
    # -----------------------------------------------------

    async def department_exists(
        self,
        dept_id: int,
        session: AsyncSession
    ):

        department = await session.get(
            Department,
            dept_id
        )

        return department is not None


    # -----------------------------------------------------
    # CREATE HR
    # -----------------------------------------------------

    async def create(
        self,
        hr: HR,
        session: AsyncSession
    ):

        session.add(hr)

        await session.commit()

        await session.refresh(hr)

        return hr


    # -----------------------------------------------------
    # UPDATE HR
    # -----------------------------------------------------

    async def update(
        self,
        hr_id: int,
        hr_data: HR,
        session: AsyncSession
    ):

        existing = await session.get(
            HR,
            hr_id
        )

        if not existing:
            return None

        existing.hr_name = hr_data.hr_name
        existing.designation = hr_data.designation
        existing.email = hr_data.email
        existing.phone = hr_data.phone
        existing.dept_id = hr_data.dept_id

        await session.commit()

        await session.refresh(existing)

        return existing


    # -----------------------------------------------------
    # DELETE HR
    # -----------------------------------------------------

    async def delete(
        self,
        hr_id: int,
        session: AsyncSession
    ):

        hr = await session.get(
            HR,
            hr_id
        )

        if not hr:
            return False

        await session.delete(hr)

        await session.commit()

        return True


# =========================================================
# USER SQL MODEL
# =========================================================

class UserSQLModel:

    # -----------------------------------------------------
    # GET USER BY USERNAME
    # -----------------------------------------------------

    async def get_by_username(
        self,
        username: str,
        session: AsyncSession
    ):

        statement = select(User).where(
            User.username == username
        )

        result = await session.execute(statement)

        return result.scalar_one_or_none()


# =========================================================
# CHATBOT SQL MODEL
# =========================================================

class ChatbotSQLModel:

    # -----------------------------------------------------
    # GET MODEL RECORDS
    # -----------------------------------------------------

    async def get_records(
        self,
        model,
        session: AsyncSession,
        condition_column=None,
        condition_value=None,
        filters=None,
        fields=None
    ):

        if filters is None:
            filters = []

        if fields is None:
            fields = ["*"]


        # =================================================
        # BASE QUERY
        # =================================================

        statement = select(model)


        # =================================================
        # OLD CONDITION SUPPORT
        # =================================================
        # This keeps the existing SELECT/UPDATE/DELETE
        # functionality working.

        if condition_column is not None:

            statement = statement.where(
                condition_column == condition_value
            )


        # =================================================
        # CHECK IF DEPARTMENT JOIN IS REQUIRED
        # =================================================

        needs_department_join = False

        for filter_item in filters:

            column = filter_item.get("column")

            if (
                column == "dept_name"
                and model in (Employee, HR)
            ):

                needs_department_join = True

                break


        # =================================================
        # JOIN DEPARTMENT FOR EMPLOYEE / HR
        # =================================================

        if needs_department_join:

            statement = statement.join(
                Department,
                model.dept_id == Department.dept_id
            )


        # =================================================
        # APPLY FILTERS
        # =================================================

        for filter_item in filters:

            column_name = filter_item.get(
                "column"
            )

            operator = filter_item.get(
                "operator"
            )

            value = filter_item.get(
                "value"
            )


            # -------------------------------------------------
            # GET ACTUAL DATABASE COLUMN
            # -------------------------------------------------

            if (
                column_name == "dept_name"
                and model in (Employee, HR)
            ):

                column = Department.dept_name

            else:

                column = getattr(
                    model,
                    column_name
                )


            # =================================================
            # APPLY OPERATOR
            # =================================================

            if operator == "=":

                statement = statement.where(
                    column == value
                )


            elif operator == "!=":

                statement = statement.where(
                    column != value
                )


            elif operator == ">":

                statement = statement.where(
                    column > value
                )


            elif operator == ">=":

                statement = statement.where(
                    column >= value
                )


            elif operator == "<":

                statement = statement.where(
                    column < value
                )


            elif operator == "<=":

                statement = statement.where(
                    column <= value
                )


            elif operator == "in":

                statement = statement.where(
                    column.in_(value)
                )


            elif operator == "contains":

                statement = statement.where(
                    column.ilike(
                        f"%{value}%"
                    )
                )


        # =================================================
        # RETURN ALL FIELDS
        # =================================================

        if fields == ["*"]:

            result = await session.execute(
                statement
            )

            return result.scalars().all()


        # =================================================
        # SELECT ONLY REQUIRED FIELDS
        # =================================================

        selected_columns = []

        for field in fields:

            column = getattr(
                model,
                field
            )

            selected_columns.append(column)


        statement = select(
            *selected_columns
        ).select_from(
            model
        )


        # =================================================
        # RE-APPLY OLD CONDITION
        # =================================================

        if condition_column is not None:

            statement = statement.where(
                condition_column == condition_value
            )


        # =================================================
        # RE-APPLY DEPARTMENT JOIN
        # =================================================

        if needs_department_join:

            statement = statement.join(
                Department,
                model.dept_id == Department.dept_id
            )


        # =================================================
        # RE-APPLY FILTERS
        # =================================================

        for filter_item in filters:

            column_name = filter_item.get(
                "column"
            )

            operator = filter_item.get(
                "operator"
            )

            value = filter_item.get(
                "value"
            )


            if (
                column_name == "dept_name"
                and model in (Employee, HR)
            ):

                column = Department.dept_name

            else:

                column = getattr(
                    model,
                    column_name
                )


            if operator == "=":

                statement = statement.where(
                    column == value
                )


            elif operator == "!=":

                statement = statement.where(
                    column != value
                )


            elif operator == ">":

                statement = statement.where(
                    column > value
                )


            elif operator == ">=":

                statement = statement.where(
                    column >= value
                )


            elif operator == "<":

                statement = statement.where(
                    column < value
                )


            elif operator == "<=":

                statement = statement.where(
                    column <= value
                )


            elif operator == "in":

                statement = statement.where(
                    column.in_(value)
                )


            elif operator == "contains":

                statement = statement.where(
                    column.ilike(
                        f"%{value}%"
                    )
                )


        # =================================================
        # EXECUTE SELECTED FIELD QUERY
        # =================================================

        result = await session.execute(
            statement
        )

        rows = result.all()


        # =================================================
        # CONVERT ROWS TO DICTIONARIES
        # =================================================

        records = []

        for row in rows:

            record = {}

            for index, field in enumerate(fields):

                record[field] = row[index]

            records.append(record)


        return records


    # -----------------------------------------------------
    # CREATE RECORD
    # -----------------------------------------------------

    async def create_record(
        self,
        record,
        session: AsyncSession
    ):

        session.add(record)

        await session.commit()

        await session.refresh(record)

        return record


    # -----------------------------------------------------
    # UPDATE RECORD
    # -----------------------------------------------------

    async def update_record(
        self,
        record,
        data,
        session: AsyncSession
    ):

        for field, value in data.items():

            setattr(
                record,
                field,
                value
            )

        await session.commit()

        await session.refresh(record)

        return record


    # -----------------------------------------------------
    # DELETE RECORD
    # -----------------------------------------------------

    async def delete_record(
        self,
        record,
        session: AsyncSession
    ):

        await session.delete(record)

        await session.commit()

        return True