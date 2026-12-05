from datetime import date, datetime, timedelta

from sqlalchemy.orm import Session

from .models import (Appointment, Customer, Mechanic, NotificationLog, PreventiveReminder,
                     Quote, RepairOrder, Vehicle)


def seed_database(db: Session) -> bool:
    if db.query(Mechanic).first():
        return False
    mechanics = [Mechanic(name="Carlos Mendoza", specialty="Mecánica General", phone="600111222"),
                 Mechanic(name="Lucía Serrano", specialty="Electrónica y Diagnosis", phone="600222333"),
                 Mechanic(name="Javier Morales", specialty="Frenos y Neumáticos", phone="600333444")]
    db.add_all(mechanics); db.flush()
    names = [("Ana García", "600100001", "Seat León", "SEAT"), ("Luis Martín", "600100002", "Volkswagen Golf", "Volkswagen"),
             ("Marta Ruiz", "600100003", "Toyota Corolla", "Toyota"), ("Pablo López", "600100004", "Renault Clio", "Renault"),
             ("Elena Sánchez", "600100005", "Ford Focus", "Ford"), ("Diego Torres", "600100006", "Peugeot 308", "Peugeot")]
    plates = ["4821KLM", "9104JTR", "3312MNB", "7650HVP", "2098LGF", "5543KZC"]
    customers, vehicles = [], []
    for idx, ((name, phone, model, brand), plate) in enumerate(zip(names, plates)):
        tg_id = f"10492837{idx + 1}" if idx < 3 else None
        customer = Customer(name=name, phone=phone, email=f"{name.split()[0].lower()}@example.es", telegram_chat_id=tg_id)
        db.add(customer); db.flush(); customers.append(customer)
        vehicle = Vehicle(customer_id=customer.id, license_plate=plate, model=model, brand=brand, year=2019, current_mileage=65000)
        db.add(vehicle); db.flush(); vehicles.append(vehicle)
    states = ["pendiente", "en_revision", "esperando_piezas", "completado", "entregado", "en_revision"]
    orders = []
    for i, (state, vehicle, customer) in enumerate(zip(states, vehicles, customers)):
        order = RepairOrder(vehicle_id=vehicle.id, customer_id=customer.id, mechanic_id=mechanics[i % 3].id,
            status=state, mileage=vehicle.current_mileage, notes=["Revisión general solicitada", "Diagnosis de motor", "Esperando recambio", "Frenos listos", "Servicio realizado", "Ruido en suspensión"][i],
            estimated_total=[0, 245, 380, 185, 420, 120][i], parts_replaced=["pastillas de freno"] if i == 3 else [])
        if state == "entregado": order.delivered_at = datetime.now() - timedelta(days=4)
        db.add(order); db.flush(); orders.append(order)
    hist_parts = [["aceite 5W30", "filtro de aceite"], ["filtro de aire", "escobillas"], ["batería 60Ah"]]
    for j in range(3):
        hist_done = datetime.now() - timedelta(days=118 + j * 30)
        db.add(RepairOrder(vehicle_id=vehicles[j].id, customer_id=customers[j].id, mechanic_id=mechanics[j].id,
            status="entregado", opened_at=datetime.now() - timedelta(days=120 + j * 30), updated_at=hist_done, delivered_at=hist_done,
            mileage=52000 + j * 4000, parts_replaced=hist_parts[j],
            notes="Visita histórica de mantenimiento", estimated_total=95 + j * 30))
    db.flush()
    db.add_all([Quote(order_id=orders[1].id, description="Diagnosis y reparación", items=[{"concept":"Diagnosis", "quantity":1,"unit_price":45,"subtotal":45},{"concept":"Sensor", "quantity":1,"unit_price":200,"subtotal":200}], estimated_cost=245),
                Quote(order_id=orders[2].id, description="Sustitución de correa", items=[{"concept":"Kit distribución", "quantity":1,"unit_price":380,"subtotal":380}], estimated_cost=380, status="aprobado")])
    db.add_all([PreventiveReminder(vehicle_id=vehicles[0].id, customer_id=customers[0].id, component="aceite", condition_notes="Cambio recomendado", due_date=date.today()),
                PreventiveReminder(vehicle_id=vehicles[1].id, customer_id=customers[1].id, component="neumaticos", condition_notes="Revisar desgaste", due_date=date.today()+timedelta(days=60)),
                PreventiveReminder(vehicle_id=vehicles[2].id, customer_id=customers[2].id, component="bateria", condition_notes="Próxima revisión", due_date=date.today()+timedelta(days=180))])
    for i, (offset, hour) in enumerate([(0,"09:00"),(0,"11:00"),(1,"10:00"),(1,"12:00")]):
        db.add(Appointment(appointment_date=date.today()+timedelta(days=offset), time_slot=hour, customer_name=names[i][0], phone=names[i][1], license_plate=plates[i], vehicle_model=names[i][2], service_type="Revisión general", status="confirmada"))
    for event_name in ("vehicle.status_changed", "quote.created", "reminder.due"):
        db.add(NotificationLog(event=event_name, channel="n8n_webhook", status="sandbox", message_text="Notificación de demostración", payload={}))
    db.commit()
    return True


if __name__ == "__main__":
    from .database import SessionLocal, init_db
    init_db()
    with SessionLocal() as session:
        print("Seeded" if seed_database(session) else "Already seeded")
