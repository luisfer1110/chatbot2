import logging


def setup_logging(level: str = "INFO") -> None:
    """Configura logging básico para toda la aplicación.

    - Formato estándar con fecha, nivel, logger y mensaje.
    - Nivel de logs configurable.
    - Ajusta el nivel del logger de SQLAlchemy para evitar ruido excesivo.
    """
    level_value = getattr(logging, level.upper(), logging.INFO)
    logging.basicConfig(
        level=level_value,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    # Reducir verbosidad de SQLAlchemy engine
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)