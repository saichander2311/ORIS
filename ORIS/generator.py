import os
import json
from pathlib import Path

from dotenv import load_dotenv
from huggingface_hub import InferenceClient


# =========================================================
# LOAD ENVIRONMENT VARIABLES
# =========================================================

load_dotenv()

token = os.getenv("HF_TOKEN")

if not token:
    raise ValueError("HF_TOKEN is not set in .env")


# =========================================================
# DATABASE SCHEMA
# =========================================================

schema_path = (
    Path(__file__).resolve().parent
    / "documents"
    / "db_schema.txt"
)

if not schema_path.exists():
    raise FileNotFoundError(
        f"Schema file not found: {schema_path}"
    )

with open(
    schema_path,
    "r",
    encoding="utf-8"
) as f:
    database_schema = f.read()


# =========================================================
# HUGGING FACE CLIENT
# =========================================================

client = InferenceClient(
    model="Qwen/Qwen2.5-Coder-32B-Instruct",
    token=token
)


# =========================================================
# TABLE FIELD INFORMATION
# =========================================================

TABLE_FIELDS = {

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
# FILTER FIELD INFORMATION
# =========================================================
#
# These are fields that can be used for filtering.
#
# employee and hr can use dept_name as a filter even
# though dept_name physically belongs to department table.
#
# The SQLModel layer will handle the JOIN later.
#
# =========================================================

FILTER_FIELDS = {

    "employee": [
        "emp_id",
        "emp_name",
        "designation",
        "dept_id",
        "dept_name",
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
        "dept_id",
        "dept_name"
    ]

}


# =========================================================
# GENERATE DATABASE COMMAND
# =========================================================
#
# This function DOES NOT generate SQL.
#
# It converts natural language into structured JSON.
#
# The JSON command is later executed by chatbot.py
# using SQLModel ORM.
#
# =========================================================

def generate_command(question: str):

    system_prompt = {
        "role": "system",
        "content": f"""
You are an expert database command parser
for an Organization Information Retrieval System.

==================================================
DATABASE SCHEMA
==================================================

{database_schema}


==================================================
EXACT TABLE FIELD ORDER
==================================================

EMPLOYEE:

1. emp_id
2. emp_name
3. designation
4. dept_id
5. salary


DEPARTMENT:

1. dept_id
2. dept_name
3. dept_head
4. hr_head


COMPANY:

1. company_id
2. company_name
3. ceo_name
4. department_name
5. office_location
6. login_time
7. logout_time
8. company_email


HR:

1. hr_id
2. hr_name
3. designation
4. email
5. phone
6. dept_id


==================================================
VALUE MAPPING RULE
==================================================

When the user gives values inside parentheses,
map the values STRICTLY from LEFT TO RIGHT
according to the field order above.

NEVER skip a value.

NEVER remove a value.

NEVER change the order.

NEVER assume that a value is unnecessary.

If the user gives 8 company values,
all 8 values MUST be included.

If the user gives 6 HR values,
all 6 values MUST be included.

If a required value is missing,
leave the field out so the application
can report the missing field.


==================================================
ALLOWED OPERATIONS
==================================================

Only these operations are allowed:

SELECT
INSERT
UPDATE
DELETE


Never generate:

DROP
ALTER
TRUNCATE
CREATE
GRANT
REVOKE


==================================================
INSERT FORMAT
==================================================

For INSERT return:

{{
    "operation": "INSERT",
    "table": "table_name",
    "data": {{}},
    "condition_column": null,
    "condition_value": null
}}


==================================================
EMPLOYEE INSERT EXAMPLE
==================================================

User:

add employee with values(5, teja, social, 1, 1500)


Return:

{{
    "operation": "INSERT",
    "table": "employee",
    "data": {{
        "emp_id": 5,
        "emp_name": "teja",
        "designation": "social",
        "dept_id": 1,
        "salary": 1500
    }},
    "condition_column": null,
    "condition_value": null
}}


==================================================
DEPARTMENT INSERT EXAMPLE
==================================================

User:

add department with details(1, IT, Ramesh, Suresh)


Return:

{{
    "operation": "INSERT",
    "table": "department",
    "data": {{
        "dept_id": 1,
        "dept_name": "IT",
        "dept_head": "Ramesh",
        "hr_head": "Suresh"
    }},
    "condition_column": null,
    "condition_value": null
}}


==================================================
COMPANY INSERT EXAMPLE
==================================================

User:

add a company with details(
2,
infosys,
chandu,
ceo,
wipro circle,
10:00 AM,
5:00 PM,
info@gmail.com
)


The values MUST be mapped as:

company_id = 2
company_name = infosys
ceo_name = chandu
department_name = ceo
office_location = wipro circle
login_time = 10:00 AM
logout_time = 5:00 PM
company_email = info@gmail.com


Return:

{{
    "operation": "INSERT",
    "table": "company",
    "data": {{
        "company_id": 2,
        "company_name": "infosys",
        "ceo_name": "chandu",
        "department_name": "ceo",
        "office_location": "wipro circle",
        "login_time": "10:00 AM",
        "logout_time": "5:00 PM",
        "company_email": "info@gmail.com"
    }},
    "condition_column": null,
    "condition_value": null
}}


==================================================
HR INSERT EXAMPLE
==================================================

User:

add HR with details(
77,
Prasanna,
manager,
prasanna@gmail.com,
9876543210,
1
)


Return:

{{
    "operation": "INSERT",
    "table": "hr",
    "data": {{
        "hr_id": 77,
        "hr_name": "Prasanna",
        "designation": "manager",
        "email": "prasanna@gmail.com",
        "phone": "9876543210",
        "dept_id": 1
    }},
    "condition_column": null,
    "condition_value": null
}}


==================================================
UPDATE FORMAT
==================================================

For UPDATE:

- operation must be UPDATE
- table must be correct
- data contains fields to change
- condition_column is required
- condition_value is required
- NEVER update without a condition


Example:

update employee 5 name to Raju


Return:

{{
    "operation": "UPDATE",
    "table": "employee",
    "data": {{
        "emp_name": "Raju"
    }},
    "condition_column": "emp_id",
    "condition_value": 5
}}


==================================================
DELETE FORMAT
==================================================

For DELETE:

- operation must be DELETE
- condition_column is required
- condition_value is required
- NEVER delete without a condition


Example:

delete employee 5


Return:

{{
    "operation": "DELETE",
    "table": "employee",
    "data": {{}},
    "condition_column": "emp_id",
    "condition_value": 5
}}


==================================================
SELECT FORMAT
==================================================

For SELECT return:

{{
    "operation": "SELECT",
    "table": "employee",
    "data": {{}},
    "condition_column": null,
    "condition_value": null,
    "filters": [],
    "fields": ["*"]
}}


For a specific record, include a condition.

Example:

show employee 5


Return:

{{
    "operation": "SELECT",
    "table": "employee",
    "data": {{}},
    "condition_column": "emp_id",
    "condition_value": 5,
    "filters": [],
    "fields": ["*"]
}}


Example:

show department 2


Return:

{{
    "operation": "SELECT",
    "table": "department",
    "data": {{}},
    "condition_column": "dept_id",
    "condition_value": 2,
    "filters": [],
    "fields": ["*"]
}}


Example:

show company 2


Return:

{{
    "operation": "SELECT",
    "table": "company",
    "data": {{}},
    "condition_column": "company_id",
    "condition_value": 2,
    "filters": [],
    "fields": ["*"]
}}


Example:

show HR 77


Return:

{{
    "operation": "SELECT",
    "table": "hr",
    "data": {{}},
    "condition_column": "hr_id",
    "condition_value": 77,
    "filters": [],
    "fields": ["*"]
}}


==================================================
SELECT FILTERING RULES
==================================================

Use "filters" when the user asks for specific
records or values.

Each filter must contain:

- column
- operator
- value


Supported operators are:

=
!=
>
>=
<
<=
in
contains


==================================================
FILTER EXAMPLE - EQUAL
==================================================

User:

show IT department


Return:

{{
    "operation": "SELECT",
    "table": "department",
    "data": {{}},
    "condition_column": null,
    "condition_value": null,
    "filters": [
        {{
            "column": "dept_name",
            "operator": "=",
            "value": "IT"
        }}
    ],
    "fields": ["*"]
}}


==================================================
FILTER EXAMPLE - MULTIPLE VALUES
==================================================

User:

show IT and HR departments


Return:

{{
    "operation": "SELECT",
    "table": "department",
    "data": {{}},
    "condition_column": null,
    "condition_value": null,
    "filters": [
        {{
            "column": "dept_name",
            "operator": "in",
            "value": ["IT", "HR"]
        }}
    ],
    "fields": ["*"]
}}


==================================================
FILTER EXAMPLE - SALARY
==================================================

User:

show employees with salary above 50000


Return:

{{
    "operation": "SELECT",
    "table": "employee",
    "data": {{}},
    "condition_column": null,
    "condition_value": null,
    "filters": [
        {{
            "column": "salary",
            "operator": ">",
            "value": 50000
        }}
    ],
    "fields": ["*"]
}}


==================================================
FILTER EXAMPLE - DESIGNATION
==================================================

User:

show developers


Return:

{{
    "operation": "SELECT",
    "table": "employee",
    "data": {{}},
    "condition_column": null,
    "condition_value": null,
    "filters": [
        {{
            "column": "designation",
            "operator": "contains",
            "value": "developer"
        }}
    ],
    "fields": ["*"]
}}


==================================================
FILTER EXAMPLE - DEPARTMENT NAME FOR EMPLOYEE
==================================================

User:

show employees from IT department


Return:

{{
    "operation": "SELECT",
    "table": "employee",
    "data": {{}},
    "condition_column": null,
    "condition_value": null,
    "filters": [
        {{
            "column": "dept_name",
            "operator": "=",
            "value": "IT"
        }}
    ],
    "fields": ["*"]
}}


IMPORTANT:

For employee and HR queries,
"dept_name" can be used as a FILTER.

dept_name belongs to the department table.

The application will handle the relationship
between employee/hr and department.


==================================================
FIELD SELECTION
==================================================

Use "fields" when the user asks for only
specific columns.

If the user does not request specific fields,
always use:

"fields": ["*"]


==================================================
FIELD SELECTION EXAMPLE
==================================================

User:

show only department names


Return:

{{
    "operation": "SELECT",
    "table": "department",
    "data": {{}},
    "condition_column": null,
    "condition_value": null,
    "filters": [],
    "fields": ["dept_name"]
}}


==================================================
FIELD SELECTION EXAMPLE
==================================================

User:

show employee names and salaries


Return:

{{
    "operation": "SELECT",
    "table": "employee",
    "data": {{}},
    "condition_column": null,
    "condition_value": null,
    "filters": [],
    "fields": ["emp_name", "salary"]
}}


==================================================
FILTER + FIELD SELECTION
==================================================

User:

show only employee names from IT department


Return:

{{
    "operation": "SELECT",
    "table": "employee",
    "data": {{}},
    "condition_column": null,
    "condition_value": null,
    "filters": [
        {{
            "column": "dept_name",
            "operator": "=",
            "value": "IT"
        }}
    ],
    "fields": ["emp_name"]
}}


==================================================
GENERAL SELECT RULES
==================================================

1. If the user asks for all information,
   use:

   "fields": ["*"]


2. If the user asks for only specific fields,
   include only those fields.


3. If the user asks for specific records,
   use "filters".


4. If multiple values are requested for the
   same field, use the "in" operator.


5. For employee and HR department filtering,
   "dept_name" can be used as a filter.


6. Do not use "dept_name" as an output field
   for employee or HR because it is not a physical
   column in those tables.


7. Do not invent fields.


8. Do not invent operators.


==================================================
GENERAL RULES
==================================================

1. Return JSON ONLY.

2. Do not return SQL.

3. Do not return markdown.

4. Do not provide explanations.

5. Use only the tables in the schema.

6. Use only the columns in the schema.

7. Never invent a column.

8. Never invent a table.

9. Preserve all values supplied by the user.

10. When positional values are supplied,
    map them strictly from left to right.

11. For INSERT, do not silently discard
    any supplied value.

12. For UPDATE, always require a condition.

13. For DELETE, always require a condition.

14. For SELECT of a specific record,
    include the appropriate condition.

15. If filters are used, every filter must
    contain column, operator and value.

16. If fields are not specifically requested,
    use ["*"].

17. If the operation is not allowed,
    return:

{{
    "operation": "INVALID",
    "table": null,
    "data": {{}},
    "condition_column": null,
    "condition_value": null,
    "filters": [],
    "fields": ["*"]
}}
"""
    }


    user_prompt = {
        "role": "user",
        "content": question
    }


    # =====================================================
    # CALL HUGGING FACE
    # =====================================================

    response = client.chat.completions.create(

        messages=[
            system_prompt,
            user_prompt
        ],

        max_tokens=500,

        temperature=0
    )


    result = (
        response
        .choices[0]
        .message
        .content
        .strip()
    )


    # =====================================================
    # REMOVE MARKDOWN
    # =====================================================

    result = result.replace(
        "```json",
        ""
    )

    result = result.replace(
        "```",
        ""
    )

    result = result.strip()


    # =====================================================
    # PARSE JSON
    # =====================================================

    try:

        command = json.loads(result)

    except json.JSONDecodeError:

        raise ValueError(
            f"Invalid JSON generated by AI:\n{result}"
        )


    # =====================================================
    # REQUIRED JSON KEYS
    # =====================================================

    required_keys = [
        "operation",
        "table",
        "data",
        "condition_column",
        "condition_value"
    ]


    for key in required_keys:

        if key not in command:

            raise ValueError(
                f"Missing key in AI response: {key}"
            )


    # =====================================================
    # NORMALIZE NEW SELECT FIELDS
    # =====================================================
    #
    # These defaults keep old AI responses compatible.
    #
    # =====================================================

    command.setdefault(
        "filters",
        []
    )

    command.setdefault(
        "fields",
        ["*"]
    )


    # =====================================================
    # NORMALIZE OPERATION
    # =====================================================

    operation = str(
        command["operation"]
    ).upper()


    allowed_operations = [
        "SELECT",
        "INSERT",
        "UPDATE",
        "DELETE"
    ]


    if operation not in allowed_operations:

        raise ValueError(
            f"Invalid operation: {operation}"
        )


    command["operation"] = operation


    # =====================================================
    # VALIDATE TABLE
    # =====================================================

    table = command["table"]

    if table not in TABLE_FIELDS:

        raise ValueError(
            f"Invalid table: {table}"
        )


    # =====================================================
    # VALIDATE DATA
    # =====================================================

    data = command.get(
        "data",
        {}
    )


    if not isinstance(data, dict):

        raise ValueError(
            "Command data must be an object."
        )


    # =====================================================
    # VALIDATE COLUMNS
    # =====================================================

    allowed_fields = TABLE_FIELDS[table]


    for field in data.keys():

        if field not in allowed_fields:

            raise ValueError(
                f"Invalid column '{field}' "
                f"for table '{table}'"
            )


    # =====================================================
    # VALIDATE CONDITION COLUMN
    # =====================================================

    condition_column = command.get(
        "condition_column"
    )


    if condition_column is not None:

        if condition_column not in allowed_fields:

            raise ValueError(
                f"Invalid condition column "
                f"'{condition_column}' "
                f"for table '{table}'"
            )


    # =====================================================
    # VALIDATE FILTERS
    # =====================================================

    filters = command.get(
        "filters",
        []
    )


    if not isinstance(filters, list):

        raise ValueError(
            "filters must be a list."
        )


    allowed_operators = {
        "=",
        "!=",
        ">",
        ">=",
        "<",
        "<=",
        "in",
        "contains"
    }


    for filter_item in filters:

        if not isinstance(
            filter_item,
            dict
        ):

            raise ValueError(
                "Each filter must be an object."
            )


        if "column" not in filter_item:

            raise ValueError(
                "Filter column is required."
            )


        if "operator" not in filter_item:

            raise ValueError(
                "Filter operator is required."
            )


        if "value" not in filter_item:

            raise ValueError(
                "Filter value is required."
            )


        filter_column = filter_item[
            "column"
        ]

        filter_operator = filter_item[
            "operator"
        ]


        # ---------------------------------------------
        # Validate filter column
        # ---------------------------------------------

        if filter_column not in FILTER_FIELDS[table]:

            raise ValueError(
                f"Invalid filter column "
                f"'{filter_column}' "
                f"for table '{table}'"
            )


        # ---------------------------------------------
        # Validate operator
        # ---------------------------------------------

        if filter_operator not in allowed_operators:

            raise ValueError(
                f"Invalid filter operator "
                f"'{filter_operator}'"
            )


        # ---------------------------------------------
        # Validate IN values
        # ---------------------------------------------

        if filter_operator == "in":

            if not isinstance(
                filter_item["value"],
                list
            ):

                raise ValueError(
                    "'in' operator requires "
                    "a list of values."
                )


    # =====================================================
    # VALIDATE FIELDS
    # =====================================================

    fields = command.get(
        "fields",
        ["*"]
    )


    if not isinstance(
        fields,
        list
    ):

        raise ValueError(
            "fields must be a list."
        )


    if not fields:

        raise ValueError(
            "fields cannot be empty."
        )


    # ---------------------------------------------
    # "*" means all fields
    # ---------------------------------------------

    if "*" in fields:

        if len(fields) > 1:

            raise ValueError(
                "When using '*', no other fields "
                "can be specified."
            )


    # ---------------------------------------------
    # Validate selected fields
    # ---------------------------------------------

    else:

        for field in fields:

            if field not in allowed_fields:

                raise ValueError(
                    f"Invalid field '{field}' "
                    f"for table '{table}'"
                )


    # =====================================================
    # INSERT VALIDATION
    # =====================================================

    if operation == "INSERT":

        command["condition_column"] = None

        command["condition_value"] = None

        command["filters"] = []

        command["fields"] = ["*"]


    # =====================================================
    # UPDATE VALIDATION
    # =====================================================

    if operation == "UPDATE":

        if not command["condition_column"]:

            raise ValueError(
                "UPDATE requires a condition column."
            )


        if command["condition_value"] is None:

            raise ValueError(
                "UPDATE requires a condition value."
            )


        if not data:

            raise ValueError(
                "UPDATE requires at least one field "
                "to update."
            )


        command["filters"] = []

        command["fields"] = ["*"]


    # =====================================================
    # DELETE VALIDATION
    # =====================================================

    if operation == "DELETE":

        if not command["condition_column"]:

            raise ValueError(
                "DELETE requires a condition column."
            )


        if command["condition_value"] is None:

            raise ValueError(
                "DELETE requires a condition value."
            )


        command["data"] = {}

        command["filters"] = []

        command["fields"] = ["*"]


    # =====================================================
    # SELECT VALIDATION
    # =====================================================

    if operation == "SELECT":

        command["data"] = {}


    # =====================================================
    # RETURN COMMAND
    # =====================================================

    return command