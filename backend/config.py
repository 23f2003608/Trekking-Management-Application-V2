import os
from pathlib import Path
import socket

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / 'instance'
INSTANCE_DIR.mkdir(exist_ok=True)
ENV_FILE = BASE_DIR / '.env'


def parse_env_file(env_path: Path) -> dict:
    """Reads KEY=VALUE pairs from a .env file without requiring external packages."""
    values = {}
    if not env_path.is_file():
        return values
    try:
        for raw_line in env_path.read_text(encoding='utf-8').splitlines():
            line = raw_line.strip()
            if not line or line.startswith('#'):
                continue
            if line.startswith('export '):
                line = line[len('export '):].strip()
            if '=' not in line:
                continue
            key, value = line.split('=', 1)
            key = key.strip()
            value = value.strip()
            if not key:
                continue
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
                value = value[1:-1]
            values[key] = value
    except OSError:
        pass
    return values


def load_backend_env(override: bool = False) -> None:
    """Loads environment variables from backend/.env into os.environ."""
    for key, value in parse_env_file(ENV_FILE).items():
        if override or key not in os.environ:
            os.environ[key] = value


load_backend_env()


def _default_cache_type(host: str, port: int) -> str:
    """Uses RedisCache when Redis is reachable, else falls back to SimpleCache."""
    explicit = os.environ.get('CACHE_TYPE', '').strip()
    if explicit:
        return explicit
    try:
        with socket.create_connection((host, port), timeout=0.3):
            return 'RedisCache'
    except OSError:
        return 'SimpleCache'


_REDIS_HOST = os.environ.get('REDIS_HOST', 'localhost')
_REDIS_PORT = int(os.environ.get('REDIS_PORT', 6379))


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-it-in-prod'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or f'sqlite:///{INSTANCE_DIR / "trekking.db"}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SECURITY_PASSWORD_SALT = os.environ.get('SECURITY_PASSWORD_SALT') or 'super-salt-for-passwords'
    SECURITY_TOKEN_AUTHENTICATION_HEADER = 'Authentication-Token'

    SECURITY_FLASH_MESSAGES = False
    SECURITY_URL_PREFIX = None

    CACHE_TYPE = _default_cache_type(_REDIS_HOST, _REDIS_PORT)
    CACHE_REDIS_HOST = _REDIS_HOST
    CACHE_REDIS_PORT = _REDIS_PORT
    CACHE_REDIS_DB = 0
    CACHE_DEFAULT_TIMEOUT = 300

    CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL', 'redis://localhost:6379/1')
    CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', 'redis://localhost:6379/2')

    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'localhost')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 1025))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'False') == 'True'
    MAIL_USE_SSL = os.environ.get('MAIL_USE_SSL', 'False') == 'True'
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@trekkingapp.com')

    DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY', '')
    DEEPSEEK_BASE_URL = os.environ.get('DEEPSEEK_BASE_URL', 'https://api.deepseek.com')
    DEEPSEEK_MODEL = os.environ.get('DEEPSEEK_MODEL', 'deepseek-chat')
