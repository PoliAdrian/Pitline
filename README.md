# Pitline

Aplicación web de gestión integral para talleres mecánicos con notificaciones automáticas a clientes vía **n8n + Telegram**, aprobación rápida de presupuestos en 1 clic, alertas de mantenimiento preventivo y chatbot en Python.

> El nombre de la aplicación está centralizado en `APP_NAME` (`.env` / `backend/`) y `frontend/src/config/brand.ts` para poder renombrarla en un único punto.

## Funcionalidades principales

- **Recepción rápida de vehículos**: alta instantánea de cliente, vehículo y orden de reparación con 4 campos mínimos.
- **Pipeline de estados con avisos automáticos**: `pendiente` → `en_revision` → `esperando_piezas` → `completado` → `entregado` (incluye enlace automático a reseña de Google al entregar).
- **Historial completo por vehículo**: reparaciones anteriores, fechas, kilometraje, piezas sustituidas y notas del mecánico.
- **Presupuestos con aprobación pública**: generación de enlace seguro (`/aprobar/:token`) para que el cliente apruebe o rechace desde el móvil sin iniciar sesión.
- **Mantenimiento preventivo**: recordatorios programables (pastillas de freno, neumáticos, batería, correa, aceite) disparados por cron de n8n.
- **Citas, carga de mecánicos y métricas**: agenda diaria, reparto de carga por mecánico y facturación estimada.
- **Chatbot de taller en Python**: responde precios orientativos, horarios, citas y consulta el estado de un vehículo por matrícula (funciona en el sandbox web y conectado a Telegram vía n8n).

## Stack tecnológico

- **Backend**: Python 3.12, FastAPI, SQLAlchemy, SQLite (persistente en `/app/data`), Pydantic v2, pytest.
- **Frontend**: React + TypeScript + Vite (modo claro/oscuro, diseño *open-canvas* sin tarjetas innecesarias).
- **Automatización**: n8n + Bot de Telegram (plantillas listas para importar en `n8n/workflows/`).
- **Despliegue**: Contenedor único multi-stage Docker listo para **Coolify**.

## Desarrollo local

### 1. Variables de entorno

```bash
cp .env.example .env
```

### 2. Backend (FastAPI)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API y Swagger disponibles en `http://localhost:8000/docs` y healthcheck en `http://localhost:8000/health`.

### 3. Frontend (Vite)

```bash
cd frontend
npm install
npm run dev
```

### 4. Tests

```bash
cd backend
pytest
```

## Integración n8n + Telegram

1. Importa los flujos de `n8n/workflows/` en tu instancia de n8n:
   - `pitline-telegram-notifications.json`: recibe eventos (`vehicle.status_changed`, `quote.created`, `vehicle.delivered`, `reminder.due`) y envía el mensaje por Telegram con botones de acción.
   - `pitline-telegram-chatbot.json`: reenvía mensajes entrantes de Telegram a `POST /api/chatbot/message`.
   - `pitline-preventive-reminders-cron.json`: dispara `POST /api/reminders/dispatch-due` diariamente.
2. Configura `N8N_WEBHOOK_URL` y `TELEGRAM_BOT_TOKEN` en `.env` (si `N8N_WEBHOOK_URL` está vacío, Pitline opera en **modo sandbox** registrando todas las notificaciones en base de datos para pruebas locales).

## Despliegue en Coolify

1. Crea un nuevo recurso en Coolify apuntando a `PoliAdrian/Pitline` (rama `main`) usando **Dockerfile** o **Docker Compose** (`docker-compose.yml`).
2. Añade las variables de `.env.example` en el panel de entorno de Coolify (`PUBLIC_APP_URL` con tu dominio HTTPS).
3. Verifica que el volumen persistente esté montado en `/app/data` para conservar `pitline.db` entre despliegues.
4. Coolify validará el estado automáticamente con `HEALTHCHECK` sobre `GET /health` en el puerto `8000`.

## Metodología multi-agente

Este repositorio sigue la metodología basada en GitHub Issues adaptada de `BauDahn/claude-central` para trabajar con **Antigravity + Swarm + Codex** y sumar colaboradores en otras máquinas (como Marcgui). Consulta [docs/METODOLOGIA.md](docs/METODOLOGIA.md) y [scripts/equipo.py](scripts/equipo.py).
