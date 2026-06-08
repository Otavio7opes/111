"""
Autenticação de usuários com bcrypt.
Gerencia o usuário ativo na sessão atual (em memória).
"""
import bcrypt
from database.queries.auth_queries import get_user_by_username, update_last_access


# Usuário logado na sessão atual
_current_user: dict | None = None


def login(username: str, password: str) -> dict:
    """
    Autentica o usuário.

    Returns:
        dict com dados do usuário se autenticado com sucesso.

    Raises:
        ValueError: se usuário não encontrado ou senha incorreta.
    """
    global _current_user

    user = get_user_by_username(username)
    if not user:
        raise ValueError('Usuário não encontrado.')

    if not bcrypt.checkpw(password.encode(), user['password'].encode()):
        raise ValueError('Senha incorreta.')

    update_last_access(user['id'])
    _current_user = user
    return user


def logout():
    """Encerra a sessão atual."""
    global _current_user
    _current_user = None


def get_current_user() -> dict | None:
    """Retorna o usuário logado ou None."""
    return _current_user


def is_professor() -> bool:
    """Verifica se o usuário logado é professor."""
    return _current_user is not None and _current_user.get('role') == 'professor'


def hash_password(plain: str) -> str:
    """Gera hash bcrypt de uma senha. Usar ao cadastrar novos usuários."""
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()
