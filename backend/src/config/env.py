import os

from dotenv import load_dotenv

# Values already set in the environment (for example by docker-compose) take precedence.
load_dotenv()

_db_url = os.getenv("DB_URL")
if not _db_url:
    raise ValueError("Falta la variable de entorno DB_URL")

DB_URL: str = _db_url

# Comma-separated origins allowed to call the API. "*" allows any origin.
CORS_ORIGINS: list[str] = [
    origin.strip() for origin in os.getenv("CORS_ORIGINS", "*").split(",") if origin.strip()
]
