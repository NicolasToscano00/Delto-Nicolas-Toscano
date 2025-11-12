from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from src import config
from src.models.movement import Movement
from src.models.loan import Loan

@dataclass
class User:
    user_id: str
    name: Optional[str] = None
    pin: str = config.DEFAULT_PIN
    balance: float = 0.0
    profile: str = "standard"
    interactions: int = 0
    movements: List[Movement] = field(default_factory=list)
    loans: List[Loan] = field(default_factory=list)

    def add_movement(self, movement: Movement):
        self.movements.append(movement)

    def add_loan(self, loan: Loan):
        self.loans.append(loan)

    def increment_interactions(self):
        self.interactions += 1

    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_id": self.user_id,
            "name": self.name,
            "pin": self.pin,
            "balance": self.balance,
            "profile": self.profile,
            "interactions": self.interactions,
            "movements": [m.to_dict() for m in self.movements],
            "loans": [l.to_dict() for l in self.loans],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "User":
        user = cls(
            user_id=data["user_id"],
            name=data.get("name"),
            pin=data.get("pin", config.DEFAULT_PIN),
            balance=data.get("balance", 0.0),
            profile=data.get("profile", "standard"),
            interactions=data.get("interactions", 0),
        )
        user.movements = [Movement.from_dict(m) for m in data.get("movements", [])]
        user.loans = [Loan.from_dict(l) for l in data.get("loans", [])]
        return user
