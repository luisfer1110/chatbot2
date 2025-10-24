from typing import Optional
import logging

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

try:
    from tenacity import retry, stop_after_attempt, wait_exponential
except Exception:
    # Si tenacity no está instalado aún, definimos un decorador no-op
    def retry(*args, **kwargs):
        def decorator(fn):
            return fn
        return decorator

    def stop_after_attempt(n):
        return None

    def wait_exponential(min=1, max=10):
        return None

from .config import Config


def get_engine(config: Config) -> Engine:
    """Crea un Engine de SQLAlchemy con ajustes para reconexión y timeouts.

    - pool_pre_ping True: valida la conexión antes de usarla (reconecta si está caída)
    - pool_recycle: recicla conexiones para evitar timeouts por inactividad
    - connect_args.connect_timeout: timeout de conexión a MySQL
    """
    engine = create_engine(
        config.database_url,
        pool_size=config.db_pool_size,
        max_overflow=config.db_max_overflow,
        pool_pre_ping=True,
        pool_recycle=config.db_pool_recycle_seconds,
        connect_args={"connect_timeout": config.request_timeout_seconds},
        future=True,
    )
    return engine


@retry(stop=stop_after_attempt(5), wait=wait_exponential(min=1, max=10))
def test_connection(engine: Engine) -> bool:
    """Realiza una consulta simple para verificar la conectividad.

    Reintenta automáticamente con backoff exponencial si falla.
    """
    logger = logging.getLogger(__name__)
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    logger.info("Conexión a la base de datos verificada")
    return True