from datetime import datetime, timedelta
from typing import Dict, Any
from src.persistencia.json_store import JsonStore
from src.logger import setup_logger

logger = setup_logger(__name__)

class AuthService:
    MAX_ATTEMPTS = 3
    BLOCK_TIME_MINUTES = 1  

    def __init__(self, store: JsonStore):
        self.store = store
        self.sessions: Dict[str, Dict[str, Any]] = {}

    # Autenticación

    def verify_pin(self, user_id: str, pin: str) -> bool:
        user = self.store.get_user(user_id)
        auth_data = user.get("auth", {"attempts": 0, "blocked_until": None})

        if auth_data.get("blocked_until"):
            try:
                blocked_until = datetime.fromisoformat(auth_data["blocked_until"])
            except (ValueError, TypeError):
                blocked_until = None

            if blocked_until and datetime.now() < blocked_until:
                logger.warning(f"Usuario {user_id} bloqueado hasta {blocked_until}.")
                return False
            else:
                auth_data["attempts"] = 0
                auth_data["blocked_until"] = None

        if pin == user["pin"]:
            logger.info(f"PIN correcto para usuario {user_id}.")
            auth_data["attempts"] = 0
            auth_data["blocked_until"] = None
            user["auth"] = auth_data
            self.store.save_user(user_id, user)
            self.sessions[user_id] = {"authenticated": True, "login_time": datetime.now()}
            return True
        else:
            auth_data["attempts"] += 1
            logger.warning(f"PIN incorrecto para usuario {user_id}. Intentos: {auth_data['attempts']}")

            if auth_data["attempts"] >= self.MAX_ATTEMPTS:
                blocked_until = datetime.now() + timedelta(minutes=self.BLOCK_TIME_MINUTES)
                auth_data["blocked_until"] = blocked_until.isoformat()
                logger.error(f"Usuario {user_id} bloqueado hasta {auth_data['blocked_until']}.")

            user["auth"] = auth_data
            self.store.save_user(user_id, user)
            return False


    # Estado de autenticación

    def is_authenticated(self, user_id: str) -> bool:
        return self.sessions.get(user_id, {}).get("authenticated", False)

    def logout(self, user_id: str):
        if user_id in self.sessions:
            self.sessions.pop(user_id)
            logger.info(f"Usuario {user_id} cerró sesión.")
