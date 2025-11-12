import asyncio
from datetime import datetime
from html import entities
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from src import config
from src.logger import setup_logger
from src.persistencia.json_store import JsonStore
from src.auth import AuthService
from src.bank_simulator import BankSimulator
from src.servicios.nlp_engine import interpret_message

logger = setup_logger(__name__)

class TelegramBotHandler:
    def __init__(self):
        self.store = JsonStore()
        self.auth = AuthService(self.store)
        self.bank = BankSimulator(self.store)

        self.app = ApplicationBuilder().token(config.TELEGRAM_TOKEN).build()

        # === Comandos básicos ===
        self.app.add_handler(CommandHandler("start", self.start))
        self.app.add_handler(CommandHandler("saldo", self.check_balance))
        self.app.add_handler(CommandHandler("movimientos", self.show_movements))
        self.app.add_handler(CommandHandler("prestamo", self.simulate_loan))
        self.app.add_handler(CommandHandler("prestamos", self.show_loans))
        self.app.add_handler(CommandHandler("info", self.show_info))
        self.app.add_handler(CommandHandler("ayuda", self.help))

        # === Mensajes de texto ===
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

    # Handlers principales

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = str(update.effective_user.id)
        user = self.store.get_user(user_id)

        await update.message.reply_text(
            f"👋 ¡Hola {update.effective_user.first_name or 'usuario'}!\n"
            "Bienvenido al Asistente Bancario Delto.\n"
            f"Por favor, ingresá tu PIN para continuar:"
        )

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = str(update.message.from_user.id)
        text = update.message.text.strip()

        # Autenticación
        if not self.auth.is_authenticated(user_id):
            if self.auth.verify_pin(user_id, text):
                await update.message.reply_text("✅ PIN correcto. ¡Bienvenido! Escribí /ayuda para ver los comandos.")
            else:
                await update.message.reply_text("❌ PIN incorrecto o usuario bloqueado. Intenta nuevamente más tarde.")
            return


        # Incrementar contador de interacciones
        self.store.increment_interactions(user_id)

        # Interpretar intención
        result = interpret_message(text)
        intent = result["intent"]
        entities = result["entities"]

        # Responder según la intención
        if intent == "saldo":
            balance = self.bank.get_balance(user_id)
            await update.message.reply_text(f"💰 Tu saldo actual es de ${balance:.2f}")

        elif intent == "movimientos":
            movements = self.bank.get_movements(user_id)
            if movements:
                msg = "📜 *Últimos movimientos:*\n\n"
                for mov in movements[-5:]:
                    msg += f"${mov['amount']}\n"
            else:
                msg = "No tenés movimientos registrados."
            await update.message.reply_text(msg)

        elif intent == "prestamo":
            amount = entities.get("amount", 0)
            months = entities.get("months", 12)
            result = self.bank.simulate_loan(user_id, amount, months)
            await update.message.reply_text(
                f"💸 Simulación de préstamo:\n"
                f"Monto: ${result.amount}\n"
                f"Plazo: {result.months} meses\n"
                f"Tasa anual: {result.rate}%\n"
                f"Cuota mensual: ${result.monthly_payment:.2f}\n"
                f"Total a pagar: ${result.total:.2f}"
            )

        elif intent == "faq":
            topic = entities.get("topic")
            if topic == "tarjetas":
                msg = "💳 Ofrecemos tarjetas Visa y Mastercard, tanto de crédito como débito."
            elif topic == "plazo_fijo":
                msg = "🏦 Un plazo fijo ofrece una tasa anual del 35%, ideal si querés rentabilidad segura."
            elif topic == "tasa":
                msg = "📈 La tasa de préstamos personales varía entre 30% y 40% anual, según el perfil."
            else:
                msg = "🤔 Puedo ayudarte con información sobre tarjetas, tasas o plazos fijos."
            await update.message.reply_text(msg)

        elif intent == "interacciones":
            count = self.store.get_interactions(user_id)
            await update.message.reply_text(f"💬 Has interactuado {count} veces con el bot.")

        elif intent == "historial_prestamos":
            loans = self.bank.get_loans(user_id)
            if not loans:
                await update.message.reply_text("📭 No tenés préstamos registrados.")
                return

            lines = ["📚 *Historial de préstamos:*", ""]
            for i, loan in enumerate(loans, start=1):
                if isinstance(loan, dict):
                    amount = loan.get("amount")
                    months = loan.get("months")
                    monthly = loan.get("monthly_payment") or loan.get("installment") or loan.get("monthlyPayment")
                    total = loan.get("total")
                    rate = loan.get("rate", "n/d")
                else:
                    amount = getattr(loan, "amount", None)
                    months = getattr(loan, "months", None)
                    monthly = getattr(loan, "monthly_payment", None)
                    total = getattr(loan, "total", None)
                    rate = getattr(loan, "rate", "n/d")

                amount = amount or 0
                months = months or 0
                monthly = monthly or 0
                total = total or 0

                lines.append(
                    f"{i}) Monto: ${amount:,.2f} — Plazo: {months} meses — "
                    f"Tasa: {rate}% — Cuota: ${monthly:,.2f} — Total: ${total:,.2f}"
                )

            await update.message.reply_text("\n".join(lines))


        elif intent == "cuanto_pagaria":
            amount = entities.get("amount", 0)
            months = entities.get("months", 12)
            result = self.bank.preview_loan(user_id, amount, months)
            await update.message.reply_text(
                f"📊 Si pidieras un préstamo de ${amount:,} a {months} meses:\n"
                f"Tasa anual: {result.rate}%\n"
                f"Cuota mensual estimada: ${result.monthly_payment:,.2f}\n"
                f"Total a pagar: ${result.total:,.2f}\n\n"
                f"💡 Esto es solo una simulación, no se ha solicitado ningún préstamo."
            )



        elif intent == "nuevo_movimiento":
            amount = entities.get("amount")
            mov_type = entities.get("type", "debit")

            if not amount:
                await update.message.reply_text("💵 ¿De cuánto fue el movimiento?")
                return

            final_amount = -amount if mov_type == "debit" else amount
            desc = "Movimiento registrado por el usuario"

            result = self.bank.add_movement(user_id, desc, final_amount)

            await update.message.reply_text(result["message"])



        else:
            await update.message.reply_text("❓ No entendí tu consulta, ¿podés reformularla?")

        self.store.save()


    
    # Comandos del bot

    async def check_balance(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = str(update.effective_user.id)
        if not self.auth.is_authenticated(user_id):
            await update.message.reply_text("🔒 Primero ingresá tu PIN.")
            return

        balance = self.bank.get_balance(user_id)
        await update.message.reply_text(f"💰 Tu saldo actual es: ${balance:,.2f}")

    async def show_movements(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = str(update.effective_user.id)
        if not self.auth.is_authenticated(user_id):
            await update.message.reply_text("🔒 Primero ingresá tu PIN.")
            return

        movements = self.bank.get_movements(user_id, limit=5)
        if not movements:
            await update.message.reply_text("📭 No hay movimientos registrados.")
            return

        text = "📜 Últimos movimientos:\n\n"
        for mov in movements:
            sign = "+" if mov["amount"] > 0 else ""
            text += f"{mov['date']} - {mov['desc']}: {sign}${mov['amount']:,.2f}\n"

        await update.message.reply_text(text)

    async def show_info(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Muestra la información general del usuario: saldo, movimientos, préstamos, interacciones."""
        user_id = str(update.effective_user.id)

        if not self.auth.is_authenticated(user_id):
            await update.message.reply_text("🔒 Primero ingresá tu PIN.")
            return

        user_data = self.store.get_user(user_id)

        balance = user_data.get("balance", 0.0)
        movements = user_data.get("movements", [])
        loans = user_data.get("loans", [])
        interactions = user_data.get("interactions", 0)
        profile = user_data.get("profile", "standard")

        # Formatear con protección
        def fmt_amount(value):
            try:
                return f"${float(value):,.2f}"
            except (ValueError, TypeError):
                return "n/d"

        msg = (
            "💼 *Información de tu cuenta:*\n\n"
            f"👤 Perfil: {profile}\n"
            f"💰 Saldo actual: {fmt_amount(balance)}\n"
            f"📊 Movimientos registrados: {len(movements)}\n"
            f"💸 Préstamos simulados: {len(loans)}\n"
            f"💬 Interacciones totales: {interactions}\n"
        )

        await update.message.reply_text(msg, parse_mode="Markdown")



    async def show_loans(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Muestra el historial de préstamos (simulados y guardados)."""
        user_id = str(update.effective_user.id)
        if not self.auth.is_authenticated(user_id):
            await update.message.reply_text("🔒 Primero ingresá tu PIN.")
            return

        user_data = self.store.get_user(user_id)
        loans = user_data.get("loans", [])

        if not loans:
            await update.message.reply_text("📭 No tenés préstamos registrados.")
            return

        lines = ["📚 *Historial de préstamos:*", ""]

        for i, loan in enumerate(loans, start=1):
            if isinstance(loan, dict):
                amount = loan.get("amount")
                months = loan.get("months")
                monthly = loan.get("monthly_payment") or loan.get("installment") or loan.get("monthlyPayment")
                total = loan.get("total")
                rate = loan.get("rate", "n/d")
            else:
                amount = getattr(loan, "amount", None)
                months = getattr(loan, "months", None)
                monthly = getattr(loan, "monthly_payment", None)
                total = getattr(loan, "total", None)
                rate = getattr(loan, "rate", "n/d")

            def fmt(value):
                if value is None:
                    return "n/d"
                try:
                    return f"${float(value):,.2f}"
                except (ValueError, TypeError):
                    return str(value)

            months_text = months if months is not None else "n/d"

            lines.append(
                f"{i}) Monto: {fmt(amount)} — Plazo: {months_text} meses — "
                f"Tasa: {rate}% — Cuota: {fmt(monthly)} — Total: {fmt(total)}"
            )

        await update.message.reply_text("\n".join(lines))



    async def simulate_loan(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = str(update.effective_user.id)
        if not self.auth.is_authenticated(user_id):
            await update.message.reply_text("🔒 Primero ingresá tu PIN.")
            return

        try:
            parts = update.message.text.split()
            amount = float(parts[1]) if len(parts) > 1 else 100000
            months = int(parts[2]) if len(parts) > 2 else 24
        except Exception:
            await update.message.reply_text("❗ Usá el formato: /prestamo [monto] [meses]\nEjemplo: /prestamo 50000 12")
            return

        loan = self.bank.simulate_loan(user_id, amount, months)
        await update.message.reply_text(
            f"💵 Simulación de préstamo:\n\n"
            f"Monto: ${loan.amount:,.2f}\n"
            f"Plazo: {loan.months} meses\n"
            f"Tasa anual: {loan.rate:.2f}%\n"
            f"Cuota mensual: ${loan.monthly_payment:,.2f}\n"
            f"Total a pagar: ${loan.total:,.2f}"
        )

    async def help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🧭 Comandos disponibles:\n"
            "/saldo → Consultar saldo actual.\n"
            "/movimientos → Ver últimos movimientos.\n"
            "/prestamo [monto] [meses] → Simular préstamo.\n"
            "/prestamos → Ver historial de préstamos simulados.\n"
            "/info → Ver información de cuenta e interacciones.\n"
            "/ayuda → Mostrar esta ayuda."
        )


    # Inicio del bot

    def run(self):
        logger.info("🤖 Bot de Telegram iniciado. Esperando mensajes...")
        self.app.run_polling()
