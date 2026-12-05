from abc import ABC, abstractmethod
from datetime import datetime, timezone

import httpx
from sqlalchemy.orm import Session

from .config import settings
from .models import NotificationLog, PreventiveReminder, Quote, RepairOrder


class NotificationProvider(ABC):
    @abstractmethod
    def send(self, payload: dict) -> None: ...


class N8nWebhookProvider(NotificationProvider):
    def send(self, payload: dict) -> None:
        with httpx.Client(timeout=5.0) as client:
            response = client.post(settings.N8N_WEBHOOK_URL, json=payload)
            response.raise_for_status()


class WhatsAppProvider(NotificationProvider):
    def send(self, payload: dict) -> None:
        raise RuntimeError("WhatsApp no está configurado")


class NotificationService:
    @staticmethod
    def dispatch(db: Session, event: str, message_text: str, *, customer=None, vehicle=None,
                 action_url: str | None = None, metadata: dict | None = None) -> NotificationLog:
        payload = {
            "event": event, "app_name": settings.APP_NAME,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "customer": customer.name if customer else None,
            "telegram_chat_id": customer.telegram_chat_id if customer else None,
            "phone": customer.phone if customer else None,
            "plate": vehicle.license_plate if vehicle else None,
            "message_text": message_text, "action_url": action_url,
            "metadata": metadata or {},
        }
        channel, status, error = "n8n_webhook", "sandbox", None
        if settings.N8N_WEBHOOK_URL:
            try:
                N8nWebhookProvider().send(payload)
                status = "sent"
            except Exception as exc:
                status, error = "failed", str(exc)
        record = NotificationLog(event=event, channel=channel, status=status,
            recipient_name=customer.name if customer else None, phone=customer.phone if customer else None,
            telegram_chat_id=customer.telegram_chat_id if customer else None,
            license_plate=vehicle.license_plate if vehicle else None, message_text=message_text,
            action_url=action_url, payload=payload, error_message=error)
        db.add(record)
        db.flush()
        return record


def notify_order_status_changed(db: Session, order: RepairOrder) -> None:
    customer, vehicle = order.customer, order.vehicle
    NotificationService.dispatch(db, "vehicle.status_changed",
        f"Hola {customer.name}, el estado de tu {vehicle.license_plate} ha cambiado a {order.status.replace('_', ' ')}.",
        customer=customer, vehicle=vehicle, metadata={"order_id": order.id, "status": order.status})
    if order.status == "entregado":
        NotificationService.dispatch(db, "vehicle.delivered",
            f"¡Gracias por confiar en {settings.APP_NAME}, {customer.name}! Esperamos que todo vaya perfecto con tu {vehicle.license_plate}. ¿Nos dejas una reseña?",
            customer=customer, vehicle=vehicle, action_url=settings.GOOGLE_REVIEW_URL,
            metadata={"order_id": order.id})


def notify_quote_created(db: Session, quote: Quote, order: RepairOrder) -> None:
    url = f"{settings.PUBLIC_APP_URL.rstrip('/')}/aprobar/{quote.token}"
    NotificationService.dispatch(db, "quote.created", f"Hola {order.customer.name}, tienes un presupuesto disponible en {settings.APP_NAME} para tu vehículo.",
        customer=order.customer, vehicle=order.vehicle, action_url=url,
        metadata={"quote_id": quote.id, "order_id": order.id, "estimated_cost": quote.estimated_cost})


def notify_quote_responded(db: Session, quote: Quote, order: RepairOrder) -> None:
    event = "quote.approved" if quote.status == "aprobado" else "quote.rejected"
    NotificationService.dispatch(db, event, f"El cliente {order.customer.name} ha {quote.status} el presupuesto.",
        customer=order.customer, vehicle=order.vehicle, metadata={"quote_id": quote.id, "comment": quote.customer_comment})


def notify_reminder_due(db: Session, reminder: PreventiveReminder) -> None:
    NotificationService.dispatch(db, "reminder.due", f"Hola {reminder.customer.name}, recuerda revisar {reminder.component} de tu vehículo {reminder.vehicle.license_plate}.",
        customer=reminder.customer, vehicle=reminder.vehicle, metadata={"reminder_id": reminder.id, "due_date": reminder.due_date.isoformat()})
