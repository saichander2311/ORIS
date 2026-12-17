from passlib.context import CryptContext
from db import get_connection


pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


username = "admin"
new_password = "admin123"

password_hash = pwd_context.hash(new_password)


conn = None
cur = None

try:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        UPDATE users
        SET password_hash = %s
        WHERE username = %s
        """,
        (password_hash, username)
    )

    if cur.rowcount == 0:
        print("User not found!")

    else:
        conn.commit()
        print("Password reset successfully!")
        print("Username:", username)
        print("New password:", new_password)

except Exception as e:
    if conn:
        conn.rollback()

    print("Error:", e)

finally:
    if cur:
        cur.close()

    if conn:
        conn.close()
