import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Optional

# Cargar .env desde la raíz del proyecto 
ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / ".env"
if ENV_PATH.exists():
    load_dotenv(dotenv_path=ENV_PATH)
else:
    # intenta cargar variables del entorno normalmente 
    load_dotenv()

def _get_env(key: str, default: Optional[str] = None, required: bool = False) -> str:
    value = os.getenv(key, default)
    if required and (value is None or value == ""):
        raise RuntimeError(f"Missing required environment variable: {key}")
    return value

# Variables principales
TELEGRAM_TOKEN: str = _get_env("TELEGRAM_TOKEN", required=True)
ENV: str = _get_env("ENV", "development")  # "development" | "production"
STORE_PATH: str = _get_env("STORE_PATH", str(ROOT / "sample_data" / "users.json"))
USE_SQLITE: bool = _get_env("USE_SQLITE", "false").lower() in ("1", "true", "yes")
DEFAULT_PIN: str = _get_env("DEFAULT_PIN", "1234")
LOG_LEVEL: str = _get_env("LOG_LEVEL", "INFO")

# Opcionales / configuración de préstamo por defecto 
DEFAULT_ANNUAL_LOAN_RATE: float = float(_get_env("DEFAULT_ANNUAL_LOAN_RATE", "38.0"))
LOAN_PROFILE_MODIFIERS = {
    "standard": float(_get_env("LOAN_MOD_STANDARD", "0.0")),   
    "premium": float(_get_env("LOAN_MOD_PREMIUM", "-2.0")),    
    "new": float(_get_env("LOAN_MOD_NEW", "+3.0")),           
}

# Export list
__all__ = [
    "TELEGRAM_TOKEN",
    "ENV",
    "STORE_PATH",
    "USE_SQLITE",
    "DEFAULT_PIN",
    "LOG_LEVEL",
    "DEFAULT_ANNUAL_LOAN_RATE",
    "LOAN_PROFILE_MODIFIERS",
    "ROOT",
]
