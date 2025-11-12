from dataclasses import dataclass, asdict
from typing import Dict, Any

@dataclass
class Loan:
    amount: float
    months: int
    monthly_payment: float
    total: float
    rate: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Loan":
        return cls(**data)
