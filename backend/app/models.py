import enum
import secrets
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Enum, Float, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class OrderStatus(str, enum.Enum):
    pendiente = "pendiente"
    en_revision = "en_revision"
    esperando_piezas = "esperando_piezas"
    completado = "completado"
    entregado = "entregado"


class QuoteStatus(str, enum.Enum):
    pendiente = "pendiente"
    aprobado = "aprobado"
    rechazado = "rechazado"


class Mechanic(Base):
    __tablename__ = "mechanics"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    specialty: Mapped[str] = mapped_column(String(160))
    phone: Mapped[str] = mapped_column(String(40), default="")
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Customer(Base):
    __tablename__ = "customers"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    phone: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    email: Mapped[str | None] = mapped_column(String(160), nullable=True)
    telegram_chat_id: Mapped[str | None] = mapped_column(String(80), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    vehicles: Mapped[list["Vehicle"]] = relationship(back_populates="customer")


class Vehicle(Base):
    __tablename__ = "vehicles"
    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    license_plate: Mapped[str] = mapped_column(String(12), unique=True, index=True)
    model: Mapped[str] = mapped_column(String(120))
    brand: Mapped[str | None] = mapped_column(String(80), nullable=True)
    year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    current_mileage: Mapped[int | None] = mapped_column(Integer, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    customer: Mapped[Customer] = relationship(back_populates="vehicles")

    @staticmethod
    def normalize_plate(value: str) -> str:
        return "".join(value.upper().split()).replace("-", "")

    @staticmethod
    def _normalize(value: str) -> str:
        return Vehicle.normalize_plate(value)


from sqlalchemy import event


@event.listens_for(Vehicle.license_plate, "set", retval=True)
def normalize_license_plate(target, value, oldvalue, initiator):
    return Vehicle.normalize_plate(value) if value else value


class RepairOrder(Base):
    __tablename__ = "repair_orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"))
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    mechanic_id: Mapped[int | None] = mapped_column(ForeignKey("mechanics.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="pendiente")
    opened_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    mileage: Mapped[int | None] = mapped_column(Integer, nullable=True)
    parts_replaced: Mapped[list] = mapped_column(JSON, default=list)
    notes: Mapped[str] = mapped_column(Text, default="")
    estimated_total: Mapped[float] = mapped_column(Float, default=0.0)
    vehicle: Mapped[Vehicle] = relationship()
    customer: Mapped[Customer] = relationship()
    mechanic: Mapped[Mechanic | None] = relationship()


class Quote(Base):
    __tablename__ = "quotes"
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("repair_orders.id"))
    token: Mapped[str] = mapped_column(String(80), unique=True, index=True, default=lambda: secrets.token_urlsafe(24))
    description: Mapped[str] = mapped_column(Text)
    items: Mapped[list] = mapped_column(JSON, default=list)
    estimated_cost: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[str] = mapped_column(String(20), default="pendiente")
    customer_comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    responded_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    order: Mapped[RepairOrder] = relationship()


class PreventiveReminder(Base):
    __tablename__ = "preventive_reminders"
    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"))
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    component: Mapped[str] = mapped_column(String(30))
    condition_notes: Mapped[str] = mapped_column(Text, default="")
    due_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), default="pendiente")
    sent_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    vehicle: Mapped[Vehicle] = relationship()
    customer: Mapped[Customer] = relationship()


class Appointment(Base):
    __tablename__ = "appointments"
    id: Mapped[int] = mapped_column(primary_key=True)
    appointment_date: Mapped[date] = mapped_column(Date)
    time_slot: Mapped[str] = mapped_column(String(10))
    customer_name: Mapped[str] = mapped_column(String(120))
    phone: Mapped[str] = mapped_column(String(40))
    license_plate: Mapped[str | None] = mapped_column(String(12), nullable=True)
    vehicle_model: Mapped[str | None] = mapped_column(String(120), nullable=True)
    service_type: Mapped[str] = mapped_column(String(120))
    status: Mapped[str] = mapped_column(String(20), default="solicitada")
    mechanic_id: Mapped[int | None] = mapped_column(ForeignKey("mechanics.id"), nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class NotificationLog(Base):
    __tablename__ = "notification_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    event: Mapped[str] = mapped_column(String(100))
    channel: Mapped[str] = mapped_column(String(30))
    status: Mapped[str] = mapped_column(String(20))
    recipient_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(40), nullable=True)
    telegram_chat_id: Mapped[str | None] = mapped_column(String(80), nullable=True)
    license_plate: Mapped[str | None] = mapped_column(String(12), nullable=True)
    message_text: Mapped[str] = mapped_column(Text)
    action_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
