import re
import unicodedata


def normalize_text(text: str) -> str:
    text = text.lower()
    text = unicodedata.normalize("NFD", text)
    text = text.encode("ascii", "ignore").decode("utf-8")
    text = re.sub(r"[^\w\s]", "", text)
    return text.strip()


def interpret_message(message: str) -> dict:
    
    text = normalize_text(message)
    entities = {}

    # --- Intención: saldo ---
    if any(word in text for word in ["saldo", "cuanto tengo", "dinero", "plata", "cuenta"]):
        return {"intent": "saldo", "entities": {}}

    # --- Intención: movimientos ---
    if any(word in text for word in ["movimiento", "gasto", "compras", "ultimos"]):
        return {"intent": "movimientos", "entities": {}}
    
    # --- Intención: consulta de cuánto pagaría (simulación sin aplicar) ---
    if any(phrase in text for phrase in ["cuanto pagaria", "cuanto pagaría", "si pido", "si solicitara", "si pidiera"]):
        amount_match = re.search(r"(\d{2,6})", text)
        if amount_match:
            entities["amount"] = int(amount_match.group(1))

        months_match = re.search(r"(\d{1,2})\s*(cuota|mes|mensual)", text)
        if months_match:
            entities["months"] = int(months_match.group(1))

        return {"intent": "cuanto_pagaria", "entities": entities}

    # --- Intención: historial de préstamos ---
    if any(word in text for word in ["prestamos solicitados", "prestamos simulados", "mis prestamos", "ver prestamos", "historial de prestamos"]):
        return {"intent": "historial_prestamos", "entities": {}}

    # --- Intención: préstamo ---
    if any(word in text for word in ["prestamo", "credito", "cuota", "pedir", "necesito", "pago", "solicitar"]):

        if any(word in text for word in ["tasa", "interes", "porcentaje"]):
            return {"intent": "faq", "entities": {"topic": "tasa"}}

        amount_match = re.search(r"(\d{2,6})", text)
        if amount_match:
            entities["amount"] = int(amount_match.group(1))

        months_match = re.search(r"(\d{1,2})\s*(cuota|mes|mensual)", text)
        if months_match:
            entities["months"] = int(months_match.group(1))

        return {"intent": "prestamo", "entities": entities}

    # --- Intención: ver número de interacciones ---
    if any(word in text for word in ["interacciones", "cuantas interacciones", "numero de interacciones", "mi actividad", "cuantas veces"]):
        return {"intent": "interacciones", "entities": {}}

    
    # --- Intención: consultas generales ---
    if any(word in text for word in ["tarjeta", "plazo fijo", "deposito"]):
        topic = None
        if "tarjeta" in text:
            topic = "tarjetas"
        elif "plazo fijo" in text or "deposito" in text:
            topic = "plazo_fijo"
        return {"intent": "faq", "entities": {"topic": topic}}
    
    # --- Intención: nuevo movimiento ---
    if any(word in text for word in ["gasto", "compra", "pague", "pago", "ingreso", "recibi", "deposito"]):

        amount_match = re.search(r"(\d{1,6})", text)
        amount = float(amount_match.group(1)) if amount_match else None

        if any(w in text for w in ["pague", "gasto", "compra"]):
            mov_type = "debit"
        else:
            mov_type = "credit"

        return {"intent": "nuevo_movimiento", "entities": {"amount": amount, "type": mov_type}}


    # --- Si no se reconoce ---
    return {"intent": "unknown", "entities": {}}
