# Rol: Frontend

Hereda [`_comun.md`](./_comun.md).

## Propiedad de archivos
- `frontend/**`

## Misión
Construir la interfaz web de **Pitline** en React + TypeScript + Vite siguiendo fielmente `docs/DESIGN_SPEC.md` (estética *open-canvas*, sin AI-slop, modo claro/oscuro).

## Responsabilidades
- Centralizar el nombre de marca en `frontend/src/config/brand.ts` (`APP_NAME`).
- Implementar todas las vistas definidas en `docs/DESIGN_SPEC.md`: Taller, Citas, Clientes, Presupuestos, Preventivo, Automatización/Chatbot y la vista pública `/aprobar/:token`.
- Respetar presupuestos tipográficos (`tabular-nums` en matrículas, precios, kilometraje y contadores), contrastes en modo claro/oscuro y diseño responsive desktop/móvil.
- Consumir el contrato real de la API (`/api/...`) con estados de carga y error claros en español.
- Verificar `npm run build` sin errores de TypeScript ni advertencias críticas antes de reportar `LISTO`.
