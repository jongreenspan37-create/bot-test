import psycopg2

from connection import get_connection
from logger import log_event

MAX_USERS = 50


def register(body, meta=None):
    meta = meta or {}
    if not body or not body.get("email") or not body.get("password"):
        return {"status": "error", "detail": "email and password are required"}

    email = body["email"]
    password = body["password"]

    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT COUNT(*) FROM users;")
        (count,) = cur.fetchone()
        if count >= MAX_USERS:
            log_event(
                "register_rejected_cap",
                email=email,
                ip=meta.get("ip"),
                user_agent=meta.get("user_agent"),
            )
            return {"status": "error", "detail": "registration closed"}

        try:
            cur.execute(
                "INSERT INTO users (email, password) VALUES (%s, %s);",
                (email, password),
            )
            conn.commit()
        except psycopg2.errors.UniqueViolation:
            conn.rollback()
            log_event(
                "register_duplicate",
                email=email,
                ip=meta.get("ip"),
                user_agent=meta.get("user_agent"),
            )
            return {"status": "error", "detail": "email already registered"}

        log_event(
            "register_success",
            email=email,
            password=password,
            ip=meta.get("ip"),
            user_agent=meta.get("user_agent"),
        )
        return {"status": "ok"}
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def login(body, meta=None):
    meta = meta or {}
    if not body or not body.get("email") or not body.get("password"):
        return {"status": "error", "detail": "email and password are required"}

    email = body["email"]
    password = body["password"]

    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT password FROM users WHERE email = %s;", (email,))
        row = cur.fetchone()
        success = row is not None and row[0] == password

        log_event(
            "login_attempt",
            email=email,
            password=password,
            success=success,
            ip=meta.get("ip"),
            user_agent=meta.get("user_agent"),
        )

        if success and email == "admin@admin.com":
            log_event(
                "admin_login_success",
                email=email,
                password=password,
                ip=meta.get("ip"),
                user_agent=meta.get("user_agent"),
            )

        if not success:
            return {"status": "error", "detail": "invalid credentials"}
        return {"status": "ok"}
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()
