import logging
from typing import Any, Dict
from functools import wraps

from flask import request, abort

try:
    import jwt
    from jwt import InvalidTokenError
except Exception:  # pragma: no cover
    # Si PyJWT no está instalado aún, definimos clases dummy para evitar fallos en import
    class InvalidTokenError(Exception):
        pass

    class jwt:  # type: ignore
        @staticmethod
        def decode(*args, **kwargs):
            raise InvalidTokenError("PyJWT no instalado. Instale PyJWT para validar tokens.")

from .config import Config


def validate_token(token: str, config: Config) -> Dict[str, Any]:
    """Valida un token JWT y devuelve su payload.

    - Verifica firma, expiración, issuer y audience si están configurados.
    - Lanza InvalidTokenError en caso de token inválido.
    """
    logger = logging.getLogger(__name__)
    try:
        payload = jwt.decode(
            token,
            config.jwt_secret,
            algorithms=list(config.jwt_algorithms),
            issuer=config.token_issuer if config.token_issuer else None,
            audience=config.token_audience if config.token_audience else None,
            options={"verify_signature": True, "verify_exp": True},
        )
        return payload
    except InvalidTokenError as e:
        logger.warning(f"Token inválido: {e}")
        raise


def require_auth(config: Config):
    """Decorador para proteger endpoints Flask con autenticación Bearer JWT."""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            auth_header = request.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                abort(401)
            token = auth_header.split(" ", 1)[1]
            try:
                request.token_payload = validate_token(token, config)  # type: ignore[attr-defined]
            except InvalidTokenError:
                abort(401)
            return fn(*args, **kwargs)

        return wrapper

    return decorator