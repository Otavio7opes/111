"""
Configurações do banco de dados.
As credenciais são carregadas do arquivo .env na raiz do projeto.
NUNCA commite o arquivo .env com dados reais.
"""
import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST         = os.getenv('DB_HOST', 'localhost')
DB_PORT         = int(os.getenv('DB_PORT', 3306))
DB_NAME         = os.getenv('DB_NAME', 'defaultdb')
DB_USER         = os.getenv('DB_USER', 'avnadmin')
DB_PASSWORD     = os.getenv('DB_PASSWORD', '')
DB_SSL_REQUIRED = os.getenv('DB_SSL_REQUIRED', 'false').lower() == 'true'
