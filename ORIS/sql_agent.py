import os
import psycopg2
from dotenv import load_dotenv

# Load variables from .env
load_dotenv()



def get_connection():
    conn = psycopg2.connect(
    os.getenv("DATABASE_url")
    )

    return conn
        
        

       




def execute_sql(query):
    """Execute SQL query and return the result."""

    connection = get_connection()

    if connection is None:
        return "Unable to connect to PostgreSQL."

    try:
        cursor = connection.cursor()

        cursor.execute(query)

        # Check whether query returns data
        if cursor.description:
            columns = [column[0] for column in cursor.description]
            rows = cursor.fetchall()

            result = []

            for row in rows:
                result.append(dict(zip(columns, row)))

            return result

        else:
            connection.commit()
            return "Query executed successfully."

    except psycopg2.Error as e:
        connection.rollback()
        return f"Error executing SQL: {e}"

    finally:
        cursor.close()
        connection.close()


def sql_agent(query):
    """
    Receive a SQL query and execute it against PostgreSQL.
    """

    return execute_sql(query)


if __name__ == "__main__":

    test_query = "SELECT COUNT(*) AS total_employees FROM employee;"

    result = sql_agent(test_query)

    print("Result:")
    print(result)