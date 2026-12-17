from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from db import get_session
from models import Employee, Department, Company, HR
from sql_model import ChatbotSQLModel
from vector_db import collection
from generator import generate_command
from huggingface_hub import InferenceClient
from auth import get_current_user

from dotenv import load_dotenv

import os
import logging


# =========================================================
# LOGGING
# =========================================================

logger = logging.getLogger(__name__)


# =========================================================
# FASTAPI ROUTER
# =========================================================

router = APIRouter(
    prefix="/chatbot",
    tags=["Chatbot"],
    dependencies=[Depends(get_current_user)]
)


# =========================================================
# LOAD ENVIRONMENT VARIABLES
# =========================================================

load_dotenv()

token = os.getenv("HF_TOKEN")

if not token:
    raise ValueError("HF_TOKEN is not set in .env")


# =========================================================
# HUGGING FACE CLIENT
# =========================================================

client = InferenceClient(
    model="Qwen/Qwen2.5-Coder-32B-Instruct",
    token=token
)


# =========================================================
# CHATBOT ORM MODEL
# =========================================================

chatbot_model = ChatbotSQLModel()


# =========================================================
# REQUEST BODY
# =========================================================

class ChatRequest(BaseModel):
    question: str


# =========================================================
# POLICY KEYWORDS
# =========================================================

POLICY_KEYWORDS = [
    "work from home",
    "wfh",
    "office timing",
    "office timings",
    "working hours",
    "casual leave",
    "sick leave",
    "leave policy",
    "probation",
    "id card",
    "professional behavior",
    "holiday",
    "attendance",
    "leave",
    "leaves",
    "rule",
    "rules",
    "office rules",
    "policy",
    "policies",
    "timings"
]


# =========================================================
# TABLE MODELS
# =========================================================

TABLE_MODELS = {
    "employee": Employee,
    "department": Department,
    "company": Company,
    "hr": HR
}


# =========================================================
# VALID TABLE COLUMNS
# =========================================================

TABLES = {
    "employee": {
        "emp_id",
        "emp_name",
        "designation",
        "dept_id",
        "salary"
    },

    "department": {
        "dept_id",
        "dept_name",
        "dept_head",
        "hr_head"
    },

    "company": {
        "company_id",
        "company_name",
        "ceo_name",
        "department_name",
        "office_location",
        "login_time",
        "logout_time",
        "company_email"
    },

    "hr": {
        "hr_id",
        "hr_name",
        "designation",
        "email",
        "phone",
        "dept_id"
    }
}


# =========================================================
# FILTER FIELDS
# =========================================================
# These are fields that can be used for filtering.
#
# dept_name is included for employee and HR because
# employee/hr are connected to department using dept_id.

FILTER_FIELDS = {
    "employee": {
        "emp_id",
        "emp_name",
        "designation",
        "dept_id",
        "dept_name",
        "salary"
    },

    "department": {
        "dept_id",
        "dept_name",
        "dept_head",
        "hr_head"
    },

    "company": {
        "company_id",
        "company_name",
        "ceo_name",
        "department_name",
        "office_location",
        "login_time",
        "logout_time",
        "company_email"
    },

    "hr": {
        "hr_id",
        "hr_name",
        "designation",
        "email",
        "phone",
        "dept_id",
        "dept_name"
    }
}


# =========================================================
# FILTER OPERATORS
# =========================================================

FILTER_OPERATORS = {
    "=",
    "!=",
    ">",
    ">=",
    "<",
    "<=",
    "in",
    "contains"
}


# =========================================================
# REQUIRED FIELDS
# =========================================================

REQUIRED_FIELDS = {
    "employee": [
        "emp_id",
        "emp_name",
        "designation",
        "dept_id",
        "salary"
    ],

    "department": [
        "dept_id",
        "dept_name",
        "dept_head",
        "hr_head"
    ],

    "company": [
        "company_id",
        "company_name",
        "ceo_name",
        "department_name",
        "office_location",
        "login_time",
        "logout_time",
        "company_email"
    ],

    "hr": [
        "hr_id",
        "hr_name",
        "designation",
        "email",
        "phone",
        "dept_id"
    ]
}


# =========================================================
# CHECK POLICY QUESTION
# =========================================================

def is_policy_question(question: str) -> bool:

    question_lower = question.lower()

    return any(
        keyword in question_lower
        for keyword in POLICY_KEYWORDS
    )


# =========================================================
# ANSWER POLICY QUESTION
# =========================================================

def answer_policy_question(question: str):

    try:

        logger.info(
            "Processing policy question."
        )

        results = collection.query(
            query_texts=[question],
            n_results=1
        )

        documents = results.get(
            "documents",
            []
        )

        if not documents or not documents[0]:

            logger.warning(
                "No policy information found."
            )

            return "Sorry, I could not find this information."

        context = documents[0][0]

        prompt = f"""
Answer the user's question using only
the information provided below.

Rules:
- Give only the answer required by the user.
- Give a short and direct answer.
- Do not include unrelated information.
- Do not mention the database.
- Do not mention ChromaDB.
- Do not mention documents.

Information:

{context}

Question:

{question}

Answer:
"""

        response = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=150,
            temperature=0
        )

        answer = (
            response
            .choices[0]
            .message
            .content
            .strip()
        )

        logger.info(
            "Policy question completed."
        )

        return answer

    except Exception:

        logger.exception(
            "Policy question failed."
        )

        return "Unable to process the policy question."


# =========================================================
# VALIDATE TABLE
# =========================================================

def validate_table(table: str) -> bool:

    return table in TABLE_MODELS


# =========================================================
# VALIDATE INSERT DATA
# =========================================================

def validate_insert_data(table, data):

    required = REQUIRED_FIELDS.get(
        table,
        []
    )

    missing_fields = []

    for field in required:

        if field not in data:

            missing_fields.append(field)

        elif data[field] is None:

            missing_fields.append(field)

        elif data[field] == "":

            missing_fields.append(field)

    return missing_fields


# =========================================================
# VALIDATE COLUMNS
# =========================================================

def validate_columns(table, data):

    valid_columns = TABLES.get(
        table,
        set()
    )

    for column in data.keys():

        if column not in valid_columns:

            return (
                False,
                f"Invalid column: {column}"
            )

    return True, ""


# =========================================================
# VALIDATE SELECT FILTERS
# =========================================================

def validate_select_filters(
    table,
    filters
):

    if not isinstance(filters, list):

        return (
            False,
            "Filters must be a list."
        )

    valid_fields = FILTER_FIELDS.get(
        table,
        set()
    )

    for filter_item in filters:

        if not isinstance(
            filter_item,
            dict
        ):

            return (
                False,
                "Each filter must be an object."
            )

        column = filter_item.get(
            "column"
        )

        operator = filter_item.get(
            "operator"
        )

        if not column:

            return (
                False,
                "Filter column is required."
            )

        if column not in valid_fields:

            return (
                False,
                f"Invalid filter column: {column}"
            )

        if operator not in FILTER_OPERATORS:

            return (
                False,
                f"Invalid filter operator: {operator}"
            )

        if "value" not in filter_item:

            return (
                False,
                f"Filter value is required for {column}."
            )

        value = filter_item.get(
            "value"
        )

        if operator == "in":

            if not isinstance(
                value,
                list
            ):

                return (
                    False,
                    f"Value for 'in' must be a list for {column}."
                )

            if not value:

                return (
                    False,
                    f"'in' list cannot be empty for {column}."
                )

    return True, ""


# =========================================================
# VALIDATE SELECT FIELDS
# =========================================================

def validate_select_fields(
    table,
    fields
):

    if not isinstance(fields, list):

        return (
            False,
            "Fields must be a list."
        )

    if not fields:

        return (
            False,
            "Fields cannot be empty."
        )

    # -----------------------------------------------------
    # SELECT ALL
    # -----------------------------------------------------

    if "*" in fields:

        if fields != ["*"]:

            return (
                False,
                "Use '*' alone when selecting all fields."
            )

        return True, ""


    # -----------------------------------------------------
    # VALIDATE INDIVIDUAL FIELDS
    # -----------------------------------------------------

    valid_fields = TABLES.get(
        table,
        set()
    )

    for field in fields:

        if field not in valid_fields:

            return (
                False,
                f"Invalid selected field: {field}"
            )

    return True, ""


# =========================================================
# GET MODEL
# =========================================================

def get_model(table):

    return TABLE_MODELS.get(
        table
    )


# =========================================================
# INSERT RECORD
# =========================================================

async def insert_record(
    command,
    session: AsyncSession
):

    table = command.get(
        "table"
    )

    data = command.get(
        "data",
        {}
    )

    if not validate_table(table):

        return "Invalid table."

    if not data:

        return "No data provided."

    valid, message = validate_columns(
        table,
        data
    )

    if not valid:

        return message

    missing_fields = validate_insert_data(
        table,
        data
    )

    if missing_fields:

        return (
            "Cannot add record.\n"
            "Missing required fields: "
            + ", ".join(missing_fields)
        )

    model = get_model(table)

    try:

        record = model(**data)

        result = await chatbot_model.create_record(
            record,
            session
        )

        logger.info(
            "INSERT completed for table: %s",
            table
        )

        return {
            "message": "Record added successfully.",
            "data": result
        }

    except Exception:

        logger.exception(
            "INSERT failed for table: %s",
            table
        )

        return "Insert Error."


# =========================================================
# UPDATE RECORD
# =========================================================

async def update_record(
    command,
    session: AsyncSession
):

    table = command.get(
        "table"
    )

    data = command.get(
        "data",
        {}
    )

    condition_column = command.get(
        "condition_column"
    )

    condition_value = command.get(
        "condition_value"
    )

    if not validate_table(table):

        return "Invalid table."

    if not condition_column:

        return "Update requires a condition."

    if condition_value is None:

        return "Update requires a condition value."

    if not data:

        return "No update data provided."

    if condition_column not in TABLES[table]:

        return (
            f"Invalid condition column: "
            f"{condition_column}"
        )

    valid, message = validate_columns(
        table,
        data
    )

    if not valid:

        return message

    model = get_model(table)

    try:

        column = getattr(
            model,
            condition_column,
            None
        )

        if column is None:

            return (
                f"Invalid condition column: "
                f"{condition_column}"
            )

        records = await chatbot_model.get_records(
            model,
            session,
            column,
            condition_value
        )

        if not records:

            return "Record not found."

        record = records[0]

        result = await chatbot_model.update_record(
            record,
            data,
            session
        )

        logger.info(
            "UPDATE completed for table: %s",
            table
        )

        return {
            "message": "Record updated successfully.",
            "data": result
        }

    except Exception:

        logger.exception(
            "UPDATE failed for table: %s",
            table
        )

        return "Update Error."


# =========================================================
# DELETE RECORD
# =========================================================

async def delete_record(
    command,
    session: AsyncSession
):

    table = command.get(
        "table"
    )

    condition_column = command.get(
        "condition_column"
    )

    condition_value = command.get(
        "condition_value"
    )

    if not validate_table(table):

        return "Invalid table."

    if not condition_column:

        return "Delete requires a condition."

    if condition_value is None:

        return "Delete requires a condition value."

    if condition_column not in TABLES[table]:

        return (
            f"Invalid condition column: "
            f"{condition_column}"
        )

    model = get_model(table)

    try:

        column = getattr(
            model,
            condition_column,
            None
        )

        if column is None:

            return (
                f"Invalid condition column: "
                f"{condition_column}"
            )

        records = await chatbot_model.get_records(
            model,
            session,
            column,
            condition_value
        )

        if not records:

            return "Record not found."

        record = records[0]

        await chatbot_model.delete_record(
            record,
            session
        )

        logger.info(
            "DELETE completed for table: %s",
            table
        )

        return {
            "message": "Record deleted successfully."
        }

    except Exception:

        logger.exception(
            "DELETE failed for table: %s",
            table
        )

        return "Delete Error."


# =========================================================
# SELECT RECORD
# =========================================================

async def execute_select(
    command,
    session: AsyncSession
):

    table = command.get(
        "table"
    )

    if not validate_table(table):

        return "Invalid table."

    model = get_model(table)

    # -----------------------------------------------------
    # OLD SELECT CONDITION
    # -----------------------------------------------------

    condition_column = command.get(
        "condition_column"
    )

    condition_value = command.get(
        "condition_value"
    )


    # -----------------------------------------------------
    # NEW FILTERS
    # -----------------------------------------------------

    filters = command.get(
        "filters",
        []
    )


    # -----------------------------------------------------
    # NEW SELECTED FIELDS
    # -----------------------------------------------------

    fields = command.get(
        "fields",
        ["*"]
    )


    # -----------------------------------------------------
    # VALIDATE FILTERS
    # -----------------------------------------------------

    valid, message = validate_select_filters(
        table,
        filters
    )

    if not valid:

        return message


    # -----------------------------------------------------
    # VALIDATE FIELDS
    # -----------------------------------------------------

    valid, message = validate_select_fields(
        table,
        fields
    )

    if not valid:

        return message


    # -----------------------------------------------------
    # OLD CONDITION VALIDATION
    # -----------------------------------------------------

    if condition_column:

        if condition_column not in TABLES[table]:

            return (
                f"Invalid condition column: "
                f"{condition_column}"
            )


    # -----------------------------------------------------
    # EXECUTE SELECT
    # -----------------------------------------------------

    try:

        column = None

        if condition_column:

            column = getattr(
                model,
                condition_column,
                None
            )

            if column is None:

                return (
                    f"Invalid condition column: "
                    f"{condition_column}"
                )


        records = await chatbot_model.get_records(
            model,
            session,
            column,
            condition_value,
            filters,
            fields
        )


        if not records:

            return "No records found."


        logger.info(
            "SELECT completed for table: %s",
            table
        )

        return records


    except Exception:

        logger.exception(
            "SELECT failed for table: %s",
            table
        )

        return "Select Error."


# =========================================================
# EXECUTE DATABASE COMMAND
# =========================================================

async def execute_command(
    command,
    question,
    session: AsyncSession
):

    operation = (
        command
        .get("operation", "")
        .upper()
    )

    logger.info(
        "Chatbot operation: %s",
        operation
    )


    # -----------------------------------------------------
    # INSERT
    # -----------------------------------------------------

    if operation == "INSERT":

        return await insert_record(
            command,
            session
        )


    # -----------------------------------------------------
    # UPDATE
    # -----------------------------------------------------

    if operation == "UPDATE":

        return await update_record(
            command,
            session
        )


    # -----------------------------------------------------
    # DELETE
    # -----------------------------------------------------

    if operation == "DELETE":

        return await delete_record(
            command,
            session
        )


    # -----------------------------------------------------
    # SELECT
    # -----------------------------------------------------

    if operation == "SELECT":

        return await execute_select(
            command,
            session
        )


    return "Invalid database operation."


# =========================================================
# MAIN CHATBOT FUNCTION
# =========================================================

async def chatbot(
    question: str,
    session: AsyncSession
):

    question = question.strip()

    if not question:

        return "Please enter a question."


    logger.info(
        "Chatbot question received."
    )


    # =====================================================
    # POLICY QUESTION
    # =====================================================

    if is_policy_question(question):

        return answer_policy_question(
            question
        )


    # =====================================================
    # DATABASE QUESTION
    # =====================================================

    try:

        command = generate_command(
            question
        )

        logger.info(
            "Chatbot command generated."
        )

        return await execute_command(
            command,
            question,
            session
        )


    except Exception:

        logger.exception(
            "Chatbot processing failed."
        )

        return "Unable to process the request."


# =========================================================
# CHATBOT API
# =========================================================

@router.post("/")
async def ask_chatbot(
    request: ChatRequest,
    session: AsyncSession = Depends(get_session)
):

    logger.info(
        "POST /chatbot/ called."
    )

    answer = await chatbot(
        request.question,
        session
    )

    return {
        "question": request.question,
        "answer": answer
    }