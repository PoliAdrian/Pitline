import re
from datetime import date, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from .config import settings
from .models import Appointment, RepairOrder, Vehicle


def process_chatbot_message(db: Session, message: str, phone=None, telegram_chat_id=None, customer_name=None) -> dict:
    text = message.lower().strip()
    plate_match = re.search(r"\b(\d{4})[ -]?([A-Z]{3})\b", message.upper())
    if plate_match:
        plate = "".join(plate_match.groups())
        vehicle = db.query(Vehicle).filter(Vehicle.license_plate == plate).first()
        if not vehicle:
            return {"reply": f"No encuentro el vehículo con matrícula {plate}. Comprueba la matrícula o contacta con el taller.", "intent": "vehicle_lookup", "metadata": {"found": False, "license_plate": plate}}
        order = db.query(RepairOrder).filter_by(vehicle_id=vehicle.id).order_by(RepairOrder.opened_at.desc()).first()
        if not order:
            return {"reply": f"He encontrado el {vehicle.model} ({plate}), pero todavía no tiene órdenes de reparación.", "intent": "vehicle_lookup", "metadata": {"found": True, "license_plate": plate}}
        mechanic = f" con {order.mechanic.name}" if order.mechanic else ""
        reply = f"Tu {vehicle.model} ({plate}) está: {order.status.replace('_', ' ')}{mechanic}."
        if order.estimated_total:
            reply += f" Presupuesto estimado: {order.estimated_total:.2f} €."
        if order.notes:
            reply += f" Nota: {order.notes}"
        return {"reply": reply, "intent": "vehicle_lookup", "metadata": {"found": True, "status": order.status, "model": vehicle.model, "mechanic": order.mechanic.name if order.mechanic else None, "estimated_total": order.estimated_total, "notes": order.notes}}
    prices = [(r"\b(aceite|revisi[oó]n)\b", "El cambio de aceite o revisión suele costar entre 75 € y 120 €.", "price_oil"), (r"(freno|pastilla)", "El cambio de frenos o pastillas suele costar entre 95 € y 180 €.", "price_brakes"), (r"(itv|pre.?itv)", "La revisión pre-ITV suele costar entre 35 € y 55 €.", "price_itv"), (r"correa", "El cambio de correa de distribución suele costar entre 380 € y 650 €.", "price_belt"), (r"neum[aá]tic", "Los neumáticos suelen costar entre 70 € y 140 € por unidad.", "price_tires"), (r"bater[ií]a", "El cambio de batería suele costar entre 90 € y 160 €.", "price_battery")]
    for pattern, reply, intent in prices:
        if re.search(pattern, text):
            return {"reply": reply, "intent": intent, "metadata": {}}
    if any(w in text for w in ("horario", "abierto", "dónde", "ubicaci", "dirección")):
        return {"reply": f"Abrimos de lunes a viernes de 08:30 a 19:00 y los sábados de 09:00 a 13:30. Estamos en tu taller {settings.APP_NAME} de confianza.", "intent": "hours_location", "metadata": {}}
    if any(w in text for w in ("cita", "reservar", "turno", "pedir hora")):
        slots = []
        for day in (date.today(), date.today() + timedelta(days=1)):
            count = db.query(func.count(Appointment.id)).filter(Appointment.appointment_date == day, Appointment.status != "cancelada").scalar() or 0
            slots.append({"date": day.isoformat(), "available": max(0, settings.DAILY_APPOINTMENT_CAPACITY - count)})
        return {"reply": "Puedo ayudarte a solicitar una cita. Dime tu nombre, teléfono, matrícula y el servicio que necesitas. Hay disponibilidad hoy y mañana según confirmación del taller.", "intent": "book_appointment", "metadata": {"availability": slots}}
    if any(w in text for w in ("hola", "buenas", "ayuda", "qué puedes")):
        return {"reply": "¡Hola! Puedo consultar el estado de una reparación por matrícula, orientarte sobre precios, horarios o ayudarte a solicitar una cita. ¿Qué necesitas?", "intent": "greeting_help", "metadata": {}}
    return {"reply": "Puedo consultar reparaciones por matrícula, precios aproximados, horarios y citas. ¿En qué puedo ayudarte?", "intent": "fallback", "metadata": {}}
