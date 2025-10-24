from dataclasses import dataclass
from typing import Tuple, Optional
import os

try:
    # Carga variables desde .env si existe
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    # Si python-dotenv no está instalado aún, la carga desde .env será omitida
    pass


@dataclass
class Config:
    """Configuración de la aplicación y la conexión.

    - database_url: URL completa de conexión (MySQL + PyMySQL), p.ej.
      mysql+pymysql://user:pass@localhost:3306/luis11_chat-bot?charset=utf8mb4
    - jwt_secret: Secreto para firmar/validar JWT
    - jwt_algorithms: Algoritmos permitidos para JWT (ej. HS256)
    - token_issuer/audience: Validaciones opcionales de claims
    - Valores de pool y timeouts: Controlan rendimiento y reconexión
    - host/port/debug: Parámetros de ejecución del servidor Flask
    """

    database_url: str
    db_pool_size: int = 5
    db_max_overflow: int = 10
    db_pool_recycle_seconds: int = 1800
    request_timeout_seconds: int = 30

    jwt_secret: str = ""
    jwt_algorithms: Tuple[str, ...] = ("HS256",)
    token_issuer: Optional[str] = None
    token_audience: Optional[str] = None

    log_level: str = "INFO"

    host: str = "0.0.0.0"
    port: int = 5000
    debug: bool = False


def load_config() -> Config:
    """Carga la configuración desde variables de entorno con valores seguros por defecto."""
    database_url = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://chatbot_user:chatbot_pass@localhost:3306/luis11_chat-bot?charset=utf8mb4",
    )

    return Config(
        database_url=database_url,
        db_pool_size=int(os.getenv("DB_POOL_SIZE", "5")),
        db_max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "10")),
        db_pool_recycle_seconds=int(os.getenv("DB_POOL_RECYCLE_SECONDS", "1800")),
        request_timeout_seconds=int(os.getenv("REQUEST_TIMEOUT_SECONDS", "30")),
        jwt_secret=os.getenv("JWT_SECRET", ""),
        jwt_algorithms=tuple(os.getenv("JWT_ALGORITHMS", "HS256").split(",")),
        token_issuer=os.getenv("TOKEN_ISSUER") or None,
        token_audience=os.getenv("TOKEN_AUDIENCE") or None,
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("DEBUG", "False").lower() in ("1", "true", "yes", "y"),
    )