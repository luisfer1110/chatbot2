# mi-chatbot: Módulo importable y conexión previa

Este proyecto ha sido preparado para funcionar como un módulo importable y para establecer la conexión previa al chatbot, siguiendo buenas prácticas de modularización, tipado, manejo de credenciales, logging y configuración flexible.

## Estructura modular

```
mi-chatbot/
├── app.py                 # Runner (puede lanzar la app Flask)
├── mysql/                 # Esquema SQL
│   └── schema.sql
├── mi_chatbot/            # Paquete importable
│   ├── __init__.py        # create_app (factoría Flask) y /health
│   ├── auth.py            # Validación de tokens JWT y decorador require_auth
│   ├── config.py          # Dataclass Config + load_config desde .env/entorno
│   ├── db.py              # Conexión a MySQL con SQLAlchemy y reintentos
│   └── logging_utils.py   # Configuración centralizada de logging
├── templates/
│   └── index.html
├── .env.example           # Variables de entorno de ejemplo
├── requirements.txt       # Dependencias del proyecto
└── README.md              # Este documento
```

## Configuración

1. Copia `.env.example` a `.env` y ajusta valores (credenciales, URL, JWT, logging, etc.).
2. Instala dependencias:

```
pip install -r requirements.txt
```

3. Inicializa la base de datos MySQL ejecutando `mysql/schema.sql` en tu servidor MySQL.

## Uso como módulo

```python
from mi_chatbot import create_app
from mi_chatbot.config import load_config

config = load_config()
app = create_app(config)

# app ahora tiene la conexión a BD lista y endpoint /health
```

Para ejecutar el servidor:

```
python app.py
```

## Conexión previa y reconexión

- Conexión gestionada por SQLAlchemy Engine con:
  - `pool_pre_ping=True` para detectar y reabrir conexiones caídas.
  - `pool_recycle` para evitar timeouts de inactividad.
  - `connect_timeout` configurable via `REQUEST_TIMEOUT_SECONDS`.
- Prueba de conexión inicial automática mediante `test_connection()` con reintentos exponenciales.

## Autenticación y validación de tokens

- Usa `mi_chatbot.auth.require_auth(config)` para proteger endpoints Flask:

```python
from mi_chatbot.auth import require_auth

@app.get('/secure')
@require_auth(app.config['CHATBOT_CONFIG'])
def secure_endpoint():
    return {'ok': True}
```

- Validación JWT con `jwt_secret`, `jwt_algorithms`, `TOKEN_ISSUER` y `TOKEN_AUDIENCE` (opcionales).

## Logging

- Configuración centralizada vía `setup_logging(level)`.
- Ajuste de nivel mediante `LOG_LEVEL` (INFO/DEBUG/WARNING...).

## Buenas prácticas y tipado

- Tipado estático Python (type hints) en todo el módulo.
- Opcional: puedes añadir mypy para chequeos estrictos.

## Pruebas de conectividad

- Endpoint `GET /health` devuelve `{"status": "ok"}` si la base de datos responde a `SELECT 1`.

## Seguridad de credenciales

- Nunca codifiques credenciales en el código.
- Usa `.env` (no lo subas a VCS) y/o variables de entorno.

## Consultas frecuentes

- ¿Dónde configuro la URL de la base de datos?
  - En `DATABASE_URL` dentro de `.env` o como variable de entorno.
- ¿Cómo valido tokens?
  - Establece `JWT_SECRET` y usa el decorador `require_auth(config)`.