from connection import get_connection


def list_products(body=None, meta=None):
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, name, price, description, stock FROM products ORDER BY id;")
        rows = cur.fetchall()
        return [
            {
                "id": r[0],
                "name": r[1],
                "price": float(r[2]),
                "description": r[3],
                "stock": r[4],
            }
            for r in rows
        ]
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()
