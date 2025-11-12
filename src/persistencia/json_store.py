import json
from pathlib import Path
from typing import Dict, Any
from src import config
from src.logger import setup_logger

logger = setup_logger(__name__)

class JsonStore:
 

    def __init__(self, file_path: str = None):
        self.file_path = Path(file_path or config.STORE_PATH)
        self.data: Dict[str, Any] = {"users": {}}
        self._load()

    # Métodos principales

    def _load(self):
        if self.file_path.exists():
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
                logger.info(f"Datos cargados desde {self.file_path}")
            except json.JSONDecodeError:
                logger.warning("Archivo JSON corrupto, creando nuevo archivo limpio.")
                self._save()
        else:
            logger.info("Archivo de datos no encontrado, creando uno nuevo.")
            self._save()

    def _save(self):
        """Guarda los datos actuales en disco."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

    # Gestión de usuarios

    def get_user(self, user_id: str) -> Dict[str, Any]:
        if user_id not in self.data["users"]:
            logger.info(f"Usuario nuevo detectado: {user_id}. Creando entrada.")
            self.data["users"][user_id] = {
                "user_id": user_id,
                "name": None,
                "pin": config.DEFAULT_PIN,
                "balance": 0.0,
                "profile": "standard",
                "interactions": 0,
                "movements": [],
                "loans": [],
                "auth": {                    
                    "attempts": 0,
                    "blocked_until": None
                }
            }
            self._save()
        return self.data["users"][user_id]

    def save_user(self, user_id: str, user_data: Dict[str, Any]):
        self.data["users"][user_id] = user_data
        self._save()

    # Movimientos y préstamos

    def add_movement(self, user_id: str, movement: Dict[str, Any]):
        user = self.get_user(user_id)
        user["movements"].append(movement)
        self._save()

    def add_loan(self, user_id: str, loan: Dict[str, Any]):
        user = self.get_user(user_id)
        if "loans" not in user:
            user["loans"] = []
        user["loans"].append(loan)
        self._save()

    # Interacciones

    def increment_interactions(self, user_id: str):
        user = self.get_user(user_id)
        user["interactions"] += 1
        self._save()
    
    def get_interactions(self, user_id: str) -> int:
        user = self.get_user(user_id)
        return user.get("interactions", 0)


    def save(self):
        self._save()

