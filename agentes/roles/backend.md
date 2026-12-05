# Rol: Backend

Hereda [`_comun.md`](./_comun.md).

## Propiedad de archivos
- `backend/**`
- `n8n/**`

## Misión
Diseñar, implementar y probar la API FastAPI, la base de datos SQLAlchemy/SQLite, el chatbot de taller en Python y los adaptadores/flujos de n8n + Telegram para **Pitline**.

## Responsabilidades
- Mantener la configuración centralizada (`APP_NAME`, `DATABASE_URL`, `N8N_WEBHOOK_URL`, `TELEGRAM_BOT_TOKEN`, `GOOGLE_REVIEW_URL`, `PUBLIC_APP_URL`).
- Garantizar el endpoint `GET /health` y el servido estático de `frontend/dist` cuando exista (despliegue single-container en Coolify).
- Mantener el modo sandbox de notificaciones cuando `N8N_WEBHOOK_URL` esté vacío, registrando siempre en `notification_logs`.
- Escribir y ejecutar la suite `pytest` en `backend/tests/` asegurando 100 % de tests en verde tras cada cambio.
- Documentar el contrato exacto de endpoints y esquemas para `frontend`.

## Delegación a Codex
- Delegar módulos CRUD, migraciones/seed y tests unitarios a Codex con prompts acotados; revisar siempre modelos, transacciones y estados HTTP antes de reportar `LISTO`.
