from datetime import date
from math import pow
from typing import List
from src import config
from src.logger import setup_logger
from src.persistencia.json_store import JsonStore
from src.models.user import User
from src.models.movement import Movement
from src.models.loan import Loan

logger = setup_logger(__name__)

class BankSimulator:
   
    def __init__(self, store: JsonStore):
        self.store = store

    # Consultas básicas

    def get_balance(self, user_id: str) -> float:
        self.store.increment_interactions(user_id)
        user_data = self.store.get_user(user_id)
        return user_data["balance"]

    def get_movements(self, user_id: str, limit: int = 5) -> List[Movement]:
        self.store.increment_interactions(user_id)
        user_data = self.store.get_user(user_id)
        movements = user_data.get("movements", [])
        return movements[-limit:]

    def get_loans(self, user_id: str) -> List[Loan]:
        self.store.increment_interactions(user_id)
        user_data = self.store.get_user(user_id)
        return user_data.get("loans", [])

    # Movimientos

    def add_movement(self, user_id: str, desc: str, amount: float):
        self.store.increment_interactions(user_id)
        user_data = self.store.get_user(user_id)
        current_balance = user_data["balance"]

        if amount < 0 and current_balance + amount < 0:
            logger.warning(f"Fondos insuficientes para {user_id}. Intentó gastar {abs(amount)}, saldo: {current_balance}")
            return {
                "success": False,
                "message": f"Fondos insuficientes. Tu saldo actual es ${current_balance:.2f}."
            }

        new_balance = current_balance + amount
        user_data["balance"] = new_balance

        movement = {
            "date": str(date.today()),
            "desc": desc,
            "amount": amount,
            "type": "credit" if amount > 0 else "debit"
        }

        logger.info(f"Nuevo movimiento para {user_id}: {desc} ({amount}), nuevo saldo: {new_balance}")
        self.store.add_movement(user_id, movement)

        return {
            "success": True,
            "message": f"Movimiento registrado correctamente. Nuevo saldo: ${new_balance:.2f}"
        }


    # Simulación de préstamos

    def simulate_loan(self, user_id: str, amount: float, months: int) -> Loan:
        self.store.increment_interactions(user_id)
        user_data = self.store.get_user(user_id)
        profile = user_data.get("profile", "standard")

        # Tasa de interés base
        base_rate = config.DEFAULT_ANNUAL_LOAN_RATE
        modifier = config.LOAN_PROFILE_MODIFIERS.get(profile, 0.0)
        annual_rate = base_rate + modifier
        monthly_rate = annual_rate / 12 / 100

        # Cálculo de cuota mensual (fórmula de préstamo amortizado)
        if monthly_rate > 0:
            monthly_payment = amount * (monthly_rate * pow(1 + monthly_rate, months)) / (pow(1 + monthly_rate, months) - 1)
        else:
            monthly_payment = amount / months

        total = monthly_payment * months

        loan = Loan(
            amount=amount,
            months=months,
            monthly_payment=round(monthly_payment, 2),
            total=round(total, 2),
            rate=annual_rate
        )

        logger.info(f"Simulación de préstamo para {user_id}: {amount} en {months} meses, tasa {annual_rate}%")
        self.store.add_loan(user_id, loan.to_dict())

        return loan

    def preview_loan(self, user_id: str, amount: float, months: int) -> Loan:
        """
        Calcula cómo sería un préstamo sin guardarlo en el historial.
        No afecta los datos del usuario ni incrementa interacciones.
        """
        user_data = self.store.get_user(user_id)
        profile = user_data.get("profile", "standard")

        base_rate = config.DEFAULT_ANNUAL_LOAN_RATE
        modifier = config.LOAN_PROFILE_MODIFIERS.get(profile, 0.0)
        annual_rate = base_rate + modifier
        monthly_rate = annual_rate / 12 / 100

        if monthly_rate > 0:
            monthly_payment = amount * (monthly_rate * pow(1 + monthly_rate, months)) / (pow(1 + monthly_rate, months) - 1)
        else:
            monthly_payment = amount / months

        total = monthly_payment * months

        return Loan(
            amount=amount,
            months=months,
            monthly_payment=round(monthly_payment, 2),
            total=round(total, 2),
            rate=annual_rate
        )
