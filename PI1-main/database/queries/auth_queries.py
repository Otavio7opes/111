"""Queries de autenticação e gestão de usuários."""
from database.connection import get_connection


def get_user_by_username(username: str) -> dict | None:
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        'SELECT id, username, password, full_name, role FROM users WHERE username = %s AND active = TRUE',
        (username,)
    )
    return cursor.fetchone()


def update_last_access(user_id: int) -> None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'UPDATE users SET last_access = NOW() WHERE id = %s',
        (user_id,)
    )
    conn.commit()
