# Plantillas n8n de Pitline

## Importar workflows

En n8n, usa **Workflows → Import from File** para importar, uno a uno, los tres archivos de `workflows/`. Configura y guarda las credenciales antes de activar cada workflow.

## Configuración

- Define `PITLINE_API_URL` en el entorno de n8n con la URL base accesible desde n8n, por ejemplo `http://pitline:8000` (sin `/` final). Se usa en las llamadas a la API del chatbot y de recordatorios.
- Configura `N8N_WEBHOOK_URL` con la URL base pública de n8n para que Pitline pueda construir la URL de recepción del webhook. La ruta del workflow de notificaciones es `/webhook/pitline-events`.
- En Telegram, crea un bot con [@BotFather](https://t.me/BotFather) usando `/newbot` y copia el token. En n8n, crea una credencial **Telegram API** llamada **Pitline Telegram Bot**, pega el token y asígnala a los nodos de Telegram y al trigger.
- Activa los workflows tras guardar las credenciales y configura en Pitline la URL del webhook y los destinos de Telegram que correspondan.

## Prueba

Prueba la integración de Pitline enviando `POST /api/integrations/n8n/test` a la API de Pitline. La prueba debe alcanzar el webhook configurado en n8n; revisa las ejecuciones en n8n si no llega.
