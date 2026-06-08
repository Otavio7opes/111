"""
Singleton de conexão com o banco de dados MySQL.
Suporta SSL (obrigatório para Aiven Cloud).
"""
import os
import mysql.connector
from mysql.connector import Error
import config


_connection = None

# Caminho para o certificado CA (Aiven exige SSL)
_CA_CERT = os.path.join(os.path.dirname(__file__), 'ca.pem')


def get_connection():
    """Retorna a conexão ativa, criando uma nova se necessário."""
    global _connection
    if _connection is None or not _connection.is_connected():
        try:
            kwargs = dict(
                host=config.DB_HOST,
                port=config.DB_PORT,
                database=config.DB_NAME,
                user=config.DB_USER,
                password=config.DB_PASSWORD,
                charset='utf8mb4',
                collation='utf8mb4_unicode_ci',
            )
            # Habilita SSL se o certificado CA existir
            if os.path.exists(_CA_CERT):
                kwargs['ssl_ca'] = _CA_CERT
                kwargs['ssl_verify_cert'] = True
            elif config.DB_SSL_REQUIRED:
                kwargs['ssl_disabled'] = False
            _connection = mysql.connector.connect(**kwargs)
        except Error as e:
            raise ConnectionError(f'Erro ao conectar ao MySQL: {e}')
    return _connection


def close_connection():
    """Fecha a conexão com o banco."""
    global _connection
    if _connection and _connection.is_connected():
        _connection.close()
        _connection = None
