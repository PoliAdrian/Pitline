"""Smoke and workflow coverage for the Pitline API."""
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.config import settings
from backend.app.database import Base, get_db
from backend.app.main import app
from backend.app.seed import seed_database


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setattr(settings, "AUTO_SEED", False)
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)
    def override_db():
        db = TestingSession()
        try: yield db
        finally: db.close()
    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as test_client:
        yield test_client, TestingSession
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)


def test_health_config_and_workflow(client):
    c, _ = client
    assert c.get("/health").json() == {"status": "ok", "app": settings.APP_NAME}
    assert c.get("/api/config").status_code == 200
    mechanic = c.post("/api/mechanics", json={"name":"Técnico","specialty":"General"}).json()
    intake = {"customer_name":"Laura Pérez","phone":"611000111","telegram_chat_id":"998877","license_plate":"1234 abc","vehicle_model":"Seat Ibiza","notes":"Revisión"}
    first = c.post("/api/orders/quick-intake", json=intake).json()
    second = c.post("/api/orders/quick-intake", json=intake).json()
    assert first["created"] and not second["created"]
    assert first["customer"]["telegram_chat_id"] == "998877"
    vehicle_id, order_id = first["vehicle"]["id"], first["order"]["id"]
    assert c.get(f"/api/vehicles/{vehicle_id}/history").json()
    assert c.patch(f"/api/orders/{order_id}/status", json={"status":"invalido"}).status_code == 422
    for status in ("en_revision", "esperando_piezas", "completado", "entregado"):
        assert c.patch(f"/api/orders/{order_id}/status", json={"status":status}).status_code == 200
    logs = c.get("/api/notifications").json()
    assert any(x["event"] == "vehicle.delivered" and x["action_url"] for x in logs)
    quote = c.post("/api/quotes", json={"order_id":order_id,"description":"Frenos","items":[{"concept":"Pastillas","quantity":1,"unit_price":100,"subtotal":100}],"estimated_cost":100}).json()
    assert f"/aprobar/{quote['token']}" in quote["approval_url"]
    pub = c.get(f"/api/public/quotes/{quote['token']}")
    assert pub.status_code == 200 and pub.json()["app_name"] == settings.APP_NAME
    assert c.post(f"/api/public/quotes/{quote['token']}/respond", json={"decision":"approve"}).json()["status"] == "aprobado"
    quote2 = c.post("/api/quotes", json={"order_id":order_id,"description":"Neumáticos","items":[{"concept":"Ruedas","quantity":2,"unit_price":90,"subtotal":180}],"estimated_cost":180}).json()
    assert c.post(f"/api/public/quotes/{quote2['token']}/decision", json={"decision":"rechazar","comment":"Más adelante"}).json()["status"] == "rechazado"
    reminder = c.post("/api/reminders", json={"vehicle_id":vehicle_id,"customer_id":first["customer"]["id"],"component":"aceite","due_date":date.today().isoformat()}).json()
    assert reminder["status"] == "pendiente"
    future_rem = c.post("/api/reminders", json={"vehicle_id":vehicle_id,"customer_id":first["customer"]["id"],"component":"pastillas_freno","months_ahead":6}).json()
    assert future_rem["status"] == "pendiente"
    assert c.post("/api/reminders/dispatch-due").json()["dispatched"] == 1
    appt = {"appointment_date":date.today().isoformat(),"time_slot":"09:00","customer_name":"Laura","phone":"611000111","service_type":"Revisión"}
    appointment = c.post("/api/appointments",json=appt).json()
    assert c.patch(f"/api/appointments/{appointment['id']}",json={"status":"confirmada"}).status_code == 200
    assert c.get("/api/appointments/capacity").json()["booked"] == 1
    summary = c.get("/api/metrics/summary").json()
    assert "active_total" in summary and "completado" in summary["active_vehicles_by_status"]
    assert c.get(f"/api/vehicles/{vehicle_id}").status_code == 200
    assert c.get("/api/orders",params={"search":"1234"}).json()
    assert c.delete(f"/api/appointments/{appointment['id']}").status_code == 200
    assert c.get(f"/api/mechanics/{mechanic['id']}").json()["active_workload"] == 0


def test_chatbot_intents(client):
    c, sessions = client
    with sessions() as db:
        seed_database(db)
    found = c.post("/api/chatbot/message", json={"message": "Estado 4821-KLM"}).json()
    assert found["intent"] == "vehicle_lookup" and found["metadata"]["found"] is True
    for message,intent in [("1234XYZ","vehicle_lookup"),("cambio de aceite","price_oil"),("pastillas de freno","price_brakes"),("pre ITV","price_itv"),("horario","hours_location"),("quiero reservar cita","book_appointment"),("hola","greeting_help"),("xylophone","fallback")]:
        result=c.post("/api/chatbot/message",json={"message":message}).json()
        assert result["intent"]==intent


def test_mechanic_customer_vehicle_crud_and_n8n(client):
    c, _ = client
    m=c.post("/api/mechanics",json={"name":"A","specialty":"B"}).json()
    assert c.patch(f"/api/mechanics/{m['id']}",json={"active":False}).json()["active"] is False
    customer=c.post("/api/customers",json={"name":"A","phone":"600"}).json()
    vehicle=c.post("/api/vehicles",json={"customer_id":customer["id"],"license_plate":"5678 abc","model":"Clio"}).json()
    assert vehicle["license_plate"]=="5678ABC"
    assert c.patch(f"/api/vehicles/{vehicle['id']}",json={"current_mileage":100}).status_code==200
    assert c.get("/api/integrations/n8n/test").status_code==405
    assert c.post("/api/integrations/n8n/test").json()["status"]=="sandbox"


def test_seed_database_idempotent(client):
    _, sessions = client
    with sessions() as db:
        assert seed_database(db) is True
        assert seed_database(db) is False
