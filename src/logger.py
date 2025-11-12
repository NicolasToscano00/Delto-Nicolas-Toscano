import logging
from src import config

def setup_logger(name: str = "delto_bot") -> logging.Logger:
   
    logger = logging.getLogger(name)

    # Evita agregar múltiples handlers si ya fue configurado
    if logger.handlers:
        return logger

    # Nivel de logs 
    level = getattr(logging, config.LOG_LEVEL.upper(), logging.INFO)
    logger.setLevel(level)

    # Formato de salida
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger
