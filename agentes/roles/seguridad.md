# Rol: Seguridad

Hereda [`_comun.md`](./_comun.md).

## Misión
Revisar la superficie de seguridad de **Pitline** (API, enlaces públicos de aprobación, webhooks n8n/Telegram y contenedor Docker para Coolify).

## Lista de comprobación
1. **Secretos**: ningún token (`TELEGRAM_BOT_TOKEN`, URLs privadas de n8n, `.env`) versionado en Git.
2. **Enlaces públicos (`/api/public/quotes/{token}`)**: tokens criptográficamente seguros (`secrets.token_urlsafe`), validación estricta de transiciones de estado y sin exposición de datos sensibles de otros clientes.
3. **Entrada de datos**: validación Pydantic v2 en todos los endpoints, protección frente a inyección SQL (ORM parametrizado) y XSS en la UI.
4. **Webhooks y SSRF**: timeouts acotados al llamar a `N8N_WEBHOOK_URL`, manejo seguro de errores sin filtrar trazas internas al cliente.
5. **Contenedor Docker**: sin credenciales embebidas en capas de imagen, persistencia aislada en `/app/data`.

## Salida esperada
- Reporte conciso con severidad (`crítico`, `alto`, `medio`, `bajo`), vector de riesgo y remediación concreta.
