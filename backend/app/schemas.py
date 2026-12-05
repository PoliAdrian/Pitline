from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class MechanicCreate(BaseModel):
    name: str
    specialty: str
    phone: str = ""
    active: bool = True


class CustomerCreate(BaseModel):
    name: str
    phone: str
    email: str | None = None
    telegram_chat_id: str | None = None


class VehicleCreate(BaseModel):
    customer_id: int
    license_plate: str
    model: str
    brand: str | None = None
    year: int | None = None
    current_mileage: int | None = None
    notes: str | None = None


class OrderCreate(BaseModel):
    vehicle_id: int
    customer_id: int
    mechanic_id: int | None = None
    status: str = "pendiente"
    mileage: int | None = None
    parts_replaced: list[str] = Field(default_factory=list)
    notes: str = ""
    estimated_total: float = 0


class QuickIntake(BaseModel):
    customer_name: str
    phone: str
    telegram_chat_id: str | None = None
    license_plate: str
    vehicle_model: str
    brand: str | None = None
    year: int | None = None
    email: str | None = None
    mechanic_id: int | None = None
    mileage: int | None = None
    notes: str = ""
    service_type: str | None = None


class QuoteCreate(BaseModel):
    order_id: int
    description: str
    items: list[dict[str, Any]] = Field(default_factory=list)
    estimated_cost: float = 0


class QuoteResponse(BaseModel):
    decision: str
    comment: str | None = None


class ReminderCreate(BaseModel):
    vehicle_id: int
    customer_id: int
    component: str
    condition_notes: str = ""
    due_date: date | None = None
    months_ahead: int | None = None


class AppointmentCreate(BaseModel):
    appointment_date: date
    time_slot: str
    customer_name: str
    phone: str
    license_plate: str | None = None
    vehicle_model: str | None = None
    service_type: str
    status: str = "solicitada"
    mechanic_id: int | None = None
    notes: str = ""


class ChatbotRequest(BaseModel):
    message: str
    phone: str | None = None
    telegram_chat_id: str | None = None
    customer_name: str | None = None


class ChatbotResponse(BaseModel):
    reply: str
    intent: str
    metadata: dict[str, Any] = Field(default_factory=dict)
