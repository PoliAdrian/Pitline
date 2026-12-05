from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from .chatbot import process_chatbot_message
from .config import settings
from .database import get_db, init_db
from .models import (Appointment, Customer, Mechanic, NotificationLog, PreventiveReminder,
                     Quote, RepairOrder, Vehicle)
from .notifications import (NotificationService, notify_order_status_changed, notify_quote_created,
                            notify_quote_responded, notify_reminder_due)
from .schemas import (AppointmentCreate, ChatbotRequest, CustomerCreate, MechanicCreate, OrderCreate,
                      QuoteCreate, QuoteResponse, QuickIntake, ReminderCreate, VehicleCreate)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    if settings.AUTO_SEED:
        from .seed import seed_database
        with next(get_db()) as db:
            seed_database(db)
    yield


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)
origins = [x.strip() for x in settings.CORS_ORIGINS.split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=["*"] if "*" in origins else origins,
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


def dump(obj) -> dict:
    from sqlalchemy.inspection import inspect
    return {c.key: getattr(obj, c.key) for c in inspect(obj).mapper.column_attrs}


def clean(data: dict) -> dict:
    return {k: v for k, v in data.items() if k in data and v is not None}


@app.get("/health")
def health(): return {"status": "ok", "app": settings.APP_NAME}


@app.get("/api/config")
def config(): return {"app_name": settings.APP_NAME, "public_app_url": settings.PUBLIC_APP_URL,
                      "google_review_url": settings.GOOGLE_REVIEW_URL, "n8n_configured": bool(settings.N8N_WEBHOOK_URL)}


def get_or_404(db, model, object_id):
    obj = db.get(model, object_id)
    if obj is None: raise HTTPException(404, "No encontrado")
    return obj


@app.get("/api/mechanics")
def mechanics(db: Session=Depends(get_db)):
    rows=[]
    for m in db.query(Mechanic).all():
        item=dump(m); item["active_workload"]=db.query(func.count(RepairOrder.id)).filter(RepairOrder.mechanic_id==m.id, RepairOrder.status.not_in(["entregado","completado"])).scalar() or 0; rows.append(item)
    return rows


@app.post("/api/mechanics")
def create_mechanic(body: MechanicCreate, db: Session=Depends(get_db)):
    x=Mechanic(**body.model_dump()); db.add(x); db.commit(); db.refresh(x); d=dump(x); d["active_workload"]=0; return d


@app.get("/api/mechanics/{item_id}")
def mechanic_get(item_id:int,db:Session=Depends(get_db)):
    x=get_or_404(db,Mechanic,item_id); d=dump(x); d["active_workload"]=db.query(RepairOrder).filter(RepairOrder.mechanic_id==x.id,RepairOrder.status.not_in(["entregado","completado"])).count(); return d


@app.patch("/api/mechanics/{item_id}")
def mechanic_patch(item_id:int, body:dict[str,Any],db:Session=Depends(get_db)):
    x=get_or_404(db,Mechanic,item_id); [setattr(x,k,v) for k,v in body.items() if hasattr(x,k)]; db.commit(); return mechanic_get(item_id,db)


@app.delete("/api/mechanics/{item_id}")
def mechanic_delete(item_id:int,db:Session=Depends(get_db)):
    x=get_or_404(db,Mechanic,item_id); db.delete(x); db.commit(); return {"ok":True}


@app.get("/api/customers")
def customers(db:Session=Depends(get_db)): return [dump(x) for x in db.query(Customer).all()]


@app.post("/api/customers")
def customer_create(body:CustomerCreate,db:Session=Depends(get_db)):
    x=Customer(**body.model_dump()); db.add(x); db.commit(); db.refresh(x); return dump(x)


@app.get("/api/customers/{item_id}")
def customer_get(item_id:int,db:Session=Depends(get_db)): return dump(get_or_404(db,Customer,item_id))


@app.patch("/api/customers/{item_id}")
def customer_patch(item_id:int,body:dict[str,Any],db:Session=Depends(get_db)):
    x=get_or_404(db,Customer,item_id); [setattr(x,k,v) for k,v in body.items() if hasattr(x,k)]; db.commit(); return dump(x)


@app.delete("/api/customers/{item_id}")
def customer_delete(item_id:int,db:Session=Depends(get_db)):
    db.delete(get_or_404(db,Customer,item_id)); db.commit(); return {"ok":True}


@app.get("/api/vehicles")
def vehicles(db:Session=Depends(get_db)): return [dump(x) for x in db.query(Vehicle).all()]


@app.post("/api/vehicles")
def vehicle_create(body:VehicleCreate,db:Session=Depends(get_db)):
    x=Vehicle(**body.model_dump()); db.add(x); db.commit(); db.refresh(x); return dump(x)


@app.get("/api/vehicles/{item_id}")
def vehicle_get(item_id:int,db:Session=Depends(get_db)): return dump(get_or_404(db,Vehicle,item_id))


@app.patch("/api/vehicles/{item_id}")
def vehicle_patch(item_id:int,body:dict[str,Any],db:Session=Depends(get_db)):
    x=get_or_404(db,Vehicle,item_id); [setattr(x,k,v) for k,v in body.items() if hasattr(x,k)]; db.commit(); return dump(x)


@app.delete("/api/vehicles/{item_id}")
def vehicle_delete(item_id:int,db:Session=Depends(get_db)):
    db.delete(get_or_404(db,Vehicle,item_id)); db.commit(); return {"ok":True}


@app.get("/api/vehicles/{item_id}/history")
def vehicle_history(item_id:int,db:Session=Depends(get_db)):
    get_or_404(db,Vehicle,item_id); return [order_view(x) for x in db.query(RepairOrder).filter_by(vehicle_id=item_id).order_by(RepairOrder.opened_at.desc()).all()]


def order_view(x):
    d=dump(x); d.update(customer={"id":x.customer.id,"name":x.customer.name,"phone":x.customer.phone}, vehicle={"id":x.vehicle.id,"license_plate":x.vehicle.license_plate,"model":x.vehicle.model,"brand":x.vehicle.brand}, mechanic={"id":x.mechanic.id,"name":x.mechanic.name} if x.mechanic else None); return d


@app.get("/api/orders")
def orders(status:str|None=None,mechanic_id:int|None=None,search:str|None=None,db:Session=Depends(get_db)):
    q=db.query(RepairOrder)
    if status:q=q.filter(RepairOrder.status==status)
    if mechanic_id:q=q.filter(RepairOrder.mechanic_id==mechanic_id)
    if search:q=q.join(Vehicle).join(Customer).filter(or_(Vehicle.license_plate.ilike(f"%{search}%"),Customer.name.ilike(f"%{search}%")))
    return [order_view(x) for x in q.order_by(RepairOrder.opened_at.desc()).all()]


@app.post("/api/orders")
def order_create(body:OrderCreate,db:Session=Depends(get_db)):
    x=RepairOrder(**body.model_dump()); db.add(x); db.commit(); db.refresh(x); return order_view(x)


@app.post("/api/orders/quick-intake")
def quick_intake(body:QuickIntake,db:Session=Depends(get_db)):
    phone=body.phone.strip(); plate=Vehicle.normalize_plate(body.license_plate)
    customer=db.query(Customer).filter_by(phone=phone).first()
    if not customer:
        customer=Customer(name=body.customer_name,phone=phone,email=body.email,telegram_chat_id=body.telegram_chat_id); db.add(customer); db.flush()
    else:
        customer.name=body.customer_name
        if body.telegram_chat_id is not None:
            customer.telegram_chat_id=body.telegram_chat_id
    vehicle=db.query(Vehicle).filter_by(license_plate=plate).first()
    if not vehicle:
        vehicle=Vehicle(customer_id=customer.id,license_plate=plate,model=body.vehicle_model,brand=body.brand,year=body.year,current_mileage=body.mileage); db.add(vehicle); db.flush()
    existing=db.query(RepairOrder).filter(RepairOrder.vehicle_id==vehicle.id,RepairOrder.status.not_in(["entregado","completado"])).order_by(RepairOrder.opened_at.desc()).first()
    if existing:return {"customer":dump(customer),"vehicle":dump(vehicle),"order":order_view(existing),"created":False}
    x=RepairOrder(vehicle_id=vehicle.id,customer_id=customer.id,mechanic_id=body.mechanic_id,mileage=body.mileage,notes=body.notes or body.service_type or ""); db.add(x); db.commit(); db.refresh(x); return {"customer":dump(customer),"vehicle":dump(vehicle),"order":order_view(x),"created":True}


@app.get("/api/orders/{item_id}")
def order_get(item_id:int,db:Session=Depends(get_db)): return order_view(get_or_404(db,RepairOrder,item_id))


@app.patch("/api/orders/{item_id}")
def order_patch(item_id:int,body:dict[str,Any],db:Session=Depends(get_db)):
    x=get_or_404(db,RepairOrder,item_id); old=x.status
    for k,v in body.items():
        if hasattr(x,k):setattr(x,k,v)
    if x.status=="entregado" and old!="entregado":x.delivered_at=datetime.now(timezone.utc)
    db.commit(); db.refresh(x)
    if x.status!=old:notify_order_status_changed(db,x);db.commit()
    return order_view(x)


VALID_ORDER_STATUSES = {"pendiente", "en_revision", "esperando_piezas", "completado", "entregado"}


@app.patch("/api/orders/{item_id}/status")
def order_status(item_id:int,body:dict[str,Any],db:Session=Depends(get_db)):
    status = body.get("status")
    if status not in VALID_ORDER_STATUSES:
        raise HTTPException(422, f"Estado no válido: {status}")
    patch_data: dict[str, Any] = {"status": status}
    if "notes" in body and body["notes"] is not None:
        patch_data["notes"] = body["notes"]
    return order_patch(item_id, patch_data, db)


@app.delete("/api/orders/{item_id}")
def order_delete(item_id:int,db:Session=Depends(get_db)):
    db.delete(get_or_404(db,RepairOrder,item_id));db.commit();return {"ok":True}


def quote_view(x: Quote) -> dict:
    return {
        **dump(x),
        "approval_url": f"{settings.PUBLIC_APP_URL.rstrip('/')}/aprobar/{x.token}",
        "customer": {"id": x.order.customer.id, "name": x.order.customer.name},
        "vehicle": {"id": x.order.vehicle.id, "license_plate": x.order.vehicle.license_plate, "model": x.order.vehicle.model},
    }


@app.get("/api/quotes")
def quotes(status:str|None=None,order_id:int|None=None,db:Session=Depends(get_db)):
    q=db.query(Quote)
    if status:q=q.filter(Quote.status==status)
    if order_id:q=q.filter(Quote.order_id==order_id)
    return [quote_view(x) for x in q.order_by(Quote.created_at.desc()).all()]


@app.post("/api/quotes")
def quote_create(body:QuoteCreate,db:Session=Depends(get_db)):
    order=get_or_404(db,RepairOrder,body.order_id); x=Quote(**body.model_dump());db.add(x);db.flush();notify_quote_created(db,x,order);db.commit();db.refresh(x);return quote_view(x)


@app.get("/api/quotes/{item_id}")
def quote_get(item_id:int,db:Session=Depends(get_db)):return quote_view(get_or_404(db,Quote,item_id))


@app.get("/api/public/quotes/{token}")
def public_quote(token:str,db:Session=Depends(get_db)):
    x=db.query(Quote).filter_by(token=token).first()
    if not x:raise HTTPException(404,"Presupuesto no encontrado")
    return {
        **dump(x),
        "app_name": settings.APP_NAME,
        "approval_url": f"{settings.PUBLIC_APP_URL.rstrip('/')}/aprobar/{x.token}",
        "customer": dump(x.order.customer),
        "vehicle": dump(x.order.vehicle),
    }


@app.post("/api/public/quotes/{token}/respond")
@app.post("/api/public/quotes/{token}/decision")
def quote_respond(token:str,body:QuoteResponse,db:Session=Depends(get_db)):
    x=db.query(Quote).filter_by(token=token).first()
    if not x:raise HTTPException(404,"Presupuesto no encontrado")
    decision=body.decision.lower()
    if decision not in ("approve","reject","aprobar","rechazar"):raise HTTPException(422,"Decisión no válida")
    x.status="aprobado" if decision in ("approve","aprobar") else "rechazado";x.customer_comment=body.comment;x.responded_at=datetime.now(timezone.utc);db.flush();notify_quote_responded(db,x,x.order);db.commit();return quote_view(x)


@app.get("/api/reminders")
def reminders(status:str|None=None,vehicle_id:int|None=None,due_only:bool=False,db:Session=Depends(get_db)):
    q=db.query(PreventiveReminder)
    if status:q=q.filter(PreventiveReminder.status==status)
    if vehicle_id:q=q.filter(PreventiveReminder.vehicle_id==vehicle_id)
    if due_only:q=q.filter(PreventiveReminder.due_date<=date.today(),PreventiveReminder.status=="pendiente")
    return [{**dump(x),"customer":{"id":x.customer.id,"name":x.customer.name,"phone":x.customer.phone},"vehicle":{"id":x.vehicle.id,"license_plate":x.vehicle.license_plate,"model":x.vehicle.model}} for x in q.all()]


@app.post("/api/reminders")
def reminder_create(body:ReminderCreate,db:Session=Depends(get_db)):
    due=body.due_date or (date.today()+timedelta(days=30*(body.months_ahead or 1)))
    x=PreventiveReminder(vehicle_id=body.vehicle_id,customer_id=body.customer_id,component=body.component,condition_notes=body.condition_notes,due_date=due);db.add(x);db.commit();db.refresh(x);return dump(x)


@app.patch("/api/reminders/{item_id}")
def reminder_patch(item_id:int,body:dict[str,Any],db:Session=Depends(get_db)):
    x=get_or_404(db,PreventiveReminder,item_id);[setattr(x,k,v) for k,v in body.items() if hasattr(x,k)];db.commit();return dump(x)


@app.delete("/api/reminders/{item_id}")
def reminder_delete(item_id:int,db:Session=Depends(get_db)):
    db.delete(get_or_404(db,PreventiveReminder,item_id));db.commit();return {"ok":True}


@app.post("/api/reminders/dispatch-due")
def reminder_dispatch_due(db:Session=Depends(get_db)):
    rows=db.query(PreventiveReminder).filter(PreventiveReminder.due_date<=date.today(),PreventiveReminder.status=="pendiente").all()
    for x in rows:notify_reminder_due(db,x);x.status="enviado";x.sent_at=datetime.now(timezone.utc)
    db.commit();return {"dispatched":len(rows)}


@app.get("/api/appointments")
def appointments(date_filter:date|None=Query(None,alias="date"),status:str|None=None,db:Session=Depends(get_db)):
    q=db.query(Appointment)
    if date_filter:q=q.filter(Appointment.appointment_date==date_filter)
    if status:q=q.filter(Appointment.status==status)
    return [dump(x) for x in q.order_by(Appointment.appointment_date,Appointment.time_slot).all()]


@app.post("/api/appointments")
def appointment_create(body:AppointmentCreate,db:Session=Depends(get_db)):
    x=Appointment(**body.model_dump());db.add(x);db.commit();db.refresh(x);return dump(x)


@app.patch("/api/appointments/{item_id}")
def appointment_patch(item_id:int,body:dict[str,Any],db:Session=Depends(get_db)):
    x=get_or_404(db,Appointment,item_id);[setattr(x,k,v) for k,v in body.items() if hasattr(x,k)];db.commit();return dump(x)


@app.delete("/api/appointments/{item_id}")
def appointment_delete(item_id:int,db:Session=Depends(get_db)):
    db.delete(get_or_404(db,Appointment,item_id));db.commit();return {"ok":True}


@app.get("/api/appointments/capacity")
def appointment_capacity(day:date|None=Query(None,alias="date"),db:Session=Depends(get_db)):
    target=day or date.today();count=db.query(Appointment).filter(Appointment.appointment_date==target,Appointment.status!="cancelada").count()
    return {"date":target,"capacity":settings.DAILY_APPOINTMENT_CAPACITY,"booked":count,"available":max(0,settings.DAILY_APPOINTMENT_CAPACITY-count)}


@app.get("/api/metrics/summary")
def metrics(db:Session=Depends(get_db)):
    active=["pendiente","en_revision","esperando_piezas"]
    all_statuses=["pendiente","en_revision","esperando_piezas","completado","entregado"]
    by_status={s:db.query(RepairOrder).filter(RepairOrder.status==s).count() for s in all_statuses}
    active_total=sum(by_status[s] for s in ("pendiente","en_revision","esperando_piezas","completado"))
    mechanics_data=[{"mechanic_id":m.id,"name":m.name,"specialty":m.specialty,"workload":db.query(RepairOrder).filter(RepairOrder.mechanic_id==m.id,RepairOrder.status.in_(active)).count()} for m in db.query(Mechanic).all()]
    pending=db.query(Quote).filter_by(status="pendiente").all();month=date.today().replace(day=1)
    completed=db.query(RepairOrder).filter(RepairOrder.status.in_(["completado","entregado"]),RepairOrder.updated_at>=datetime.combine(month,datetime.min.time())).all()
    return {"active_total":active_total,"active_vehicles_by_status":by_status,"workload_per_mechanic":mechanics_data,"pending_quotes_count":len(pending),"pending_quotes_value":sum(q.estimated_cost for q in pending),"completed_jobs_this_month":len(completed),"estimated_monthly_revenue":sum(o.estimated_total for o in completed),"pipeline_value":sum(o.estimated_total for o in db.query(RepairOrder).filter(RepairOrder.status.in_(active)).all()),"due_reminders_count":db.query(PreventiveReminder).filter(PreventiveReminder.status=="pendiente",PreventiveReminder.due_date<=date.today()).count(),"todays_appointments_count":db.query(Appointment).filter(Appointment.appointment_date==date.today(),Appointment.status!="cancelada").count()}


@app.post("/api/chatbot/message")
def chatbot(body:ChatbotRequest,db:Session=Depends(get_db)):return process_chatbot_message(db,body.message,body.phone,body.telegram_chat_id,body.customer_name)


@app.get("/api/notifications")
def notifications(event:str|None=None,status:str|None=None,limit:int=100,db:Session=Depends(get_db)):
    q=db.query(NotificationLog)
    if event:q=q.filter(NotificationLog.event==event)
    if status:q=q.filter(NotificationLog.status==status)
    return [dump(x) for x in q.order_by(NotificationLog.created_at.desc()).limit(min(limit,500)).all()]


@app.post("/api/integrations/n8n/test")
def n8n_test(db:Session=Depends(get_db)):
    rec=NotificationService.dispatch(db,"integration.test",f"Prueba de integración {settings.APP_NAME}",metadata={"test":True});db.commit();return {"status":rec.status,"event":rec.event,"error":rec.error_message,"payload":rec.payload}


repo_root=Path(__file__).resolve().parents[2]
dist=repo_root/"frontend"/"dist"
if dist.exists():
    assets=dist/"assets"
    if assets.exists():app.mount("/assets",StaticFiles(directory=assets),name="assets")
    @app.exception_handler(404)
    async def spa_fallback(request: Request, exc: Exception):
        path = request.url.path
        if request.method == "GET" and not (path == "/api" or path.startswith("/api/") or path == "/health"):
            rel = path.lstrip("/")
            candidate = (dist / rel).resolve()
            if rel and candidate.is_file() and str(candidate).startswith(str(dist.resolve())):
                return FileResponse(candidate)
            return FileResponse(dist / "index.html")
        return JSONResponse({"detail": getattr(exc, "detail", "Not Found")}, status_code=404)
