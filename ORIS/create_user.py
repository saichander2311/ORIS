from passlib.context import CryptContext
from db import get_connection


pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


username = "admin"
password = "admin123"


# Hash password
password_hash = pwd_context.hash(password)


conn = None
cur = None

try:
    conn = get_connection()
    cur = conn.cursor()

    query = """
        INSERT INTO users (username, password_hash)
        VALUES (%s, %s)
    """

    cur.execute(query, (username, password_hash))

    conn.commit()

    print("User created successfully!")
    print("Username:", username)

except Exception as e:
    if conn:
        conn.rollback()

    print("Error:", e)

finally:
    if cur:
        cur.close()

    if conn:
        conn.close()
