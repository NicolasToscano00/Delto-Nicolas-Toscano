from dataclasses import dataclass, asdict
from typing import Dict, Any

@dataclass
class Movement:
    date: str
    desc: str
    amount: float
    type: str  # "credit" o "debit"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Movement":
        return cls(**data)
