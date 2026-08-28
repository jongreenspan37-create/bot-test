import psycopg2

from connection import get_connection
from logger import log_event

MAX_USERS = 10_000


def register(body, meta=None):
    meta = meta or {}
    if not body or not body.get("username") or not body.get("password"):
        return {"status": "error", "detail": "username and password are required"}

    username = body["username"]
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
                username=username,
                ip=meta.get("ip"),
                user_agent=meta.get("user_agent"),
            )
            return {"status": "error", "detail": "registration closed"}

        try:
            cur.execute(
                "INSERT INTO users (username, password) VALUES (%s, %s);",
                (username, password),
            )
            conn.commit()
        except psycopg2.errors.UniqueViolation:
            conn.rollback()
            log_event(
                "register_duplicate",
                username=username,
                ip=meta.get("ip"),
                user_agent=meta.get("user_agent"),
            )
            return {"status": "error", "detail": "username already registered"}

        log_event(
            "register_success",
            username=username,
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
    if not body or not body.get("username") or not body.get("password"):
        return {"status": "error", "detail": "username and password are required"}

    username = body["username"]
    password = body["password"]

    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT password FROM users WHERE username = %s;", (username,))
        row = cur.fetchone()
        success = row is not None and row[0] == password

        log_event(
            "login_attempt",
            username=username,
            success=success,
            ip=meta.get("ip"),
            user_agent=meta.get("user_agent"),
        )

        if success and username == "admin":
            log_event(
                "admin_login_success",
                username=username,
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
