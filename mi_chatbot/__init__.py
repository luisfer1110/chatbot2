from flask import Flask, jsonify
import logging

from .config import Config, load_config
from .logging_utils import setup_logging
from .db import get_engine, test_connection


def create_app(config: Config | None = None) -> Flask:
    """Factoría de aplicación Flask, preparada para importarse como módulo.

    - Configura logging
    - Inicializa el Engine de base de datos con reconexión
    - Verifica conectividad inicial (sin bloquear el arranque)
    - Expone endpoint /health para comprobación de estado
    """
    if config is None:
        config = load_config()

    setup_logging(config.log_level)
    app = Flask(__name__, template_folder="../templates")
    app.config["CHATBOT_CONFIG"] = config

    # Inicializar conexión a BD (Engine con pool)
    engine = get_engine(config)
    app.config["DB_ENGINE"] = engine

    # Prueba de conexión inicial (loggea error pero no bloquea el arranque)
    try:
        test_connection(engine)
    except Exception as e:  # pragma: no cover
        logging.getLogger(__name__).error(f"Fallo en prueba de conexión inicial: {e}")

    @app.get("/health")
    def health():
        try:
            test_connection(app.config["DB_ENGINE"])  # type: ignore[index]
            return jsonify({"status": "ok"}), 200
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500

    return app