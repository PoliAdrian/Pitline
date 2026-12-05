# Pitline — Especificación de Diseño UI (`anti-ai-slop-web`)

Documento rector de arquitectura visual, tokens, tipografía, microcopy y estructura de pantallas para **Pitline** (gestión operativa de taller mecánico y avisos al cliente por Telegram/n8n).

---

## 1. Reference Scouting (Herramientas Operativas Reales)

Se analizaron 5 productos web reales de alta densidad operativa (sin galerías de plantillas) para extraer decisiones estructurales aplicables a un taller mecánico:

| Referencia | Categoría | Hallazgos concretos aplicados a Pitline |
| --- | --- | --- |
| **Linear** | Gestión operativa / colas de trabajo | Superficies neutras en modo claro y oscuro (nunca negro puro `#000000`), separación mediante **hairlines de `1px`** y cambio sutil de luminancia en hover en lugar de sombras; un único acento cromático reservado a acciones primarias; filas de tabla uniformes y escaneables con metadatos alineados. |
| **Stripe Dashboard** | Operaciones financieras B2B | Uso estricto de `font-variant-numeric: tabular-nums` en importes, fechas y contadores para evitar saltos horizontales; columnas de texto alineadas a la izquierda y columnas numéricas/monetarias **alineadas a la derecha**; badges semánticos de solo lectura con tintes de baja opacidad y texto de alto contraste. |
| **Cal.com** | Agenda y vistas públicas de reserva | Vistas públicas ultra-limpias sin navegación interna (aplicado a `/aprobar/:token`); franjas horarias en formato `tabular-nums` (`09:00`, `10:30`); una única acción primaria dominante por vista; soporte nativo light/dark por variables CSS. |
| **Vercel Geist** | Panel técnico minimalista | Disciplina tipográfica suiza con **peso máximo `600` (Semibold)** para evitar pesadez visual; uso de fuente monoespaciada para identificadores técnicos (matrículas, tokens, eventos webhook); retícula de espaciado estricta en múltiplos de `4px`; colores de estado limitados a puntos indicadores y etiquetas compactas. |
| **Attio** | CRM operativo moderno | Lienzo abierto (*open canvas*) con chrome mínimo; listas de alta densidad con acciones contextuales en línea y paneles laterales (*drawers*) para detalle progresivo sin romper el contexto de la cola principal. |

---

## 2. Configuración Centralizada de Marca

El nombre del producto nunca debe ir hardcodeado en vistas ni componentes. Debe existir un único archivo de configuración:

`frontend/src/config/brand.ts`
```ts
export const APP_NAME = "Pitline";
export const APP_TAGLINE = "Gestión de taller y avisos al cliente";
export const APP_CURRENCY = "EUR";
export const APP_LOCALE = "es-ES";
export const THEME_STORAGE_KEY = "pitline-theme";
```

- **Regla de renombrado**: cambiar `APP_NAME` en `src/config/brand.ts` (y `APP_NAME` en `.env` del backend) debe actualizar automáticamente el `<title>`, el top bar, la vista pública `/aprobar/:token` y los textos del simulador.
- **Isotipo**: marca geométrica minimalista en SVG (`18×18px`, `1.5px` de trazo, `currentColor` + acento único) que evoca una línea de boxes / carril técnico, sin degradados ni efectos de brillo.

---

## 3. Sistema de Color (Modo Claro + Modo Oscuro)

### 3.1 Filosofía cromática
- **Superficies arquitectónicas neutras**: piedra cálida / tiza de taller en modo claro (reduce fatiga en pantallas bajo luz fluorescente de taller) y grafito profundo / hierro fundido en modo oscuro.
- **Un único color de acento primario**: **Naranja señal industrial** (`#C84B11` en claro / `#E86A30` en oscuro) — herencia automotriz/pit-lane, contraste WCAG AA+ y cero estética neón.
- **Colores semánticos restringidos**: solo para estados reales de reparación, presupuestos, citas y envíos. Nunca como fondos decorativos ni relleno de inputs.
- **Modo oscuro obligatorio**: controlado por `:root` y `[data-theme="dark"]`, inicializado con `prefers-color-scheme` y persistido en `localStorage` (`pitline-theme`).

### 3.2 Tokens CSS (`frontend/src/styles/tokens.css`)

```css
:root {
  /* Superficies — Modo Claro (Piedra de taller / Tiza) */
  --bg-canvas: #F7F6F2;
  --bg-surface: #FFFFFF;
  --bg-subtle: #EFECE6;
  --bg-hover: #EAE6DE;

  /* Tinta */
  --ink-primary: #141413;
  --ink-secondary: #5A5852;
  --ink-muted: #848179;
  --ink-inverse: #FFFFFF;

  /* Bordes (1px crisp hairlines, box-shadow: none) */
  --border-subtle: #E3E0D8;
  --border-strong: #CCC8BD;

  /* Acento primario único (Naranja señal industrial) */
  --accent: #C84B11;
  --accent-hover: #AE3E0B;
  --accent-subtle: rgba(200, 75, 17, 0.10);

  /* Estados semánticos */
  --state-neutral-fg: #52504A;
  --state-neutral-bg: rgba(82, 80, 74, 0.09);

  --state-info-fg: #1D58A6;
  --state-info-bg: rgba(29, 88, 166, 0.10);

  --state-warn-fg: #9A5B06;
  --state-warn-bg: rgba(180, 110, 10, 0.12);

  --state-success-fg: #166B43;
  --state-success-bg: rgba(22, 107, 67, 0.11);

  --state-danger-fg: #B42318;
  --state-danger-bg: rgba(180, 35, 24, 0.10);

  /* Geometría y espaciado */
  --radius-xs: 2px;
  --radius-sm: 4px;
  --radius-md: 6px;
  --header-height: 56px;
  --container-max: 1200px;
  --drawer-width: 460px;

  /* Tipografía */
  --font-sans: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
}

[data-theme="dark"] {
  /* Superficies — Modo Oscuro (Grafito profundo) */
  --bg-canvas: #111214;
  --bg-surface: #17181B;
  --bg-subtle: #1E2025;
  --bg-hover: #24262C;

  /* Tinta */
  --ink-primary: #F2F1EC;
  --ink-secondary: #A19F97;
  --ink-muted: #706E67;
  --ink-inverse: #111214;

  /* Bordes */
  --border-subtle: #26282F;
  --border-strong: #363943;

  /* Acento primario único */
  --accent: #E86A30;
  --accent-hover: #F37D47;
  --accent-subtle: rgba(232, 106, 48, 0.14);

  /* Estados semánticos */
  --state-neutral-fg: #B0AEA6;
  --state-neutral-bg: rgba(176, 174, 166, 0.12);

  --state-info-fg: #6EA8FE;
  --state-info-bg: rgba(110, 168, 254, 0.14);

  --state-warn-fg: #F0B44C;
  --state-warn-bg: rgba(240, 180, 76, 0.14);

  --state-success-fg: #4CC38A;
  --state-success-bg: rgba(76, 195, 138, 0.14);

  --state-danger-fg: #F26D65;
  --state-danger-bg: rgba(242, 109, 101, 0.14);
}
```

### 3.3 Mapa estricto de colores por estado de dominio

| Dominio | Código API | Etiqueta UI (ES) | Token semántico |
| --- | --- | --- | --- |
| **Reparación** | `pendiente` | Pendiente | `neutral` |
| **Reparación** | `en_revision` | En revisión | `info` |
| **Reparación** | `esperando_piezas` | Esperando piezas | `warn` |
| **Reparación** | `completado` | Completado | `success` |
| **Reparación** | `entregado` | Entregado | `neutral` (atenuado) |
| **Presupuesto** | `pendiente` | Pendiente | `warn` |
| **Presupuesto** | `aprobado` | Aprobado | `success` |
| **Presupuesto** | `rechazado` | Rechazado | `danger` |
| **Cita** | `solicitada` | Solicitada | `neutral` |
| **Cita** | `confirmada` | Confirmada | `info` |
| **Cita** | `en_taller` | En taller | `warn` |
| **Cita** | `cancelada` | Cancelada | `danger` |

---

## 4. Arquitectura de Layout (`Anti-AI-Slop`)

### 4.1 Prohibiciones absolutas
1. **Cero tarjetas flotantes ("Folio Cards")**: ninguna vista ni formulario vive encerrado en una caja blanca estrecha flotando sobre el fondo.
2. **Cero muros divididos 50/50**: prohibido partir la pantalla con un panel oscuro de marketing y un formulario comprimido.
3. **Cero dashboards Bento artificiales**: prohibido inventar matrices de tarjetas KPI con sombras, gráficos de relleno o bloques decorativos.
4. **Cero `box-shadow` decorativos, cero degradados, cero blur/glassmorphism, cero radios `> 6px` en inputs/botones/contenedores, cero emojis como iconos de UI**.

### 4.2 Barra superior fija (`56px`, ancho completo)
- **Altura**: `56px`, fondo `--bg-canvas`, `border-bottom: 1px solid var(--border-subtle)`.
- **Izquierda**: Isotipo SVG + `APP_NAME` (`15px`, `font-weight: 600`, `letter-spacing: -0.02em`).
- **Centro-izquierda (Navegación)**: Enlaces de texto plano en una línea (`14px`, `font-weight: 500`), sin fondos tipo píldora. El elemento activo usa `--ink-primary` + línea inferior de `2px` en `--accent` pegada al borde del header:
  - `Taller`
  - `Citas`
  - `Clientes`
  - `Presupuestos`
  - `Preventivo`
  - `Automatización`
- **Derecha**: Botón minimalista de icono (`32×32px`, `border-radius: 4px`, borde `1px` solo en hover) para alternar modo claro/oscuro (`Sun` / `Moon` SVG de `16px`).

### 4.3 Estructura de cada vista (Lienzo abierto, `max-width: 1200px`)

#### Vista 1: `Taller` (Cola activa — pantalla principal)
1. **Franja operativa en línea** (sin cajas ni sombras, separadores verticales `1px` y `border-bottom: 1px solid var(--border-subtle)`):
   - 4 cifras reales desde `GET /api/metrics/summary` (`tabular-nums`): `En taller`, `Esperando piezas`, `Listos`, `Est. mes (€)`.
   - Carga por mecánico a la derecha en formato compacto (`Carlos · 3`, `Marta · 2`, `Diego · 1`).
2. **Barra de entrada rápida de vehículo** directamente sobre el lienzo (`border-bottom: 1px solid var(--border-subtle)`, fondo `--bg-surface`, `padding: 16px 0` o bloque plano `1px` sin sombra):
   - 4 campos obligatorios emparejados horizontalmente en 1 fila (desktop):
     - `Cliente` (ej. `Laura Gómez`)
     - `Teléfono / Telegram` (ej. `612 345 678`)
     - `Matrícula` (ej. `4821-KLM`, monoespaciado mayúsculas)
     - `Modelo` (ej. `Seat León 1.5 TSI`)
   - Desplegable opcional en línea (`+ Detalles`: mecánico, km actuales, nota inicial) — progressive disclosure de nivel 1.
   - Botón primario único: `Registrar entrada` (`POST /api/orders/quick-intake`).
3. **Barra de filtros de cola**:
   - Pestañas con subrayado simple (`Todos`, `Pendiente`, `En revisión`, `Esperando piezas`, `Completado`, `Entregado`) + contador `tabular-nums`.
   - Input compacto de búsqueda a la derecha (`Buscar matrícula o cliente`).
4. **Lista de cola activa (filas planas con hairline `1px`)**:
   - Columnas:
     - `Matrícula`: monoespaciada (`13px`, `tabular-nums`, `font-weight: 600`, borde `1px solid var(--border-strong)`, radio `3px`, padding `2px 6px`).
     - `Vehículo y cliente`: 1 línea principal (modelo) + 1 línea secundaria corta (nombre cliente).
     - `Estado`: **selector inline** estilizado con punto de color semántico. Al cambiar, ejecuta `PATCH /api/orders/{id}/status` y muestra un aviso discreto (`toast` plano con borde `1px`) confirmando el evento despachado (`Aviso enviado por Telegram` / `Registrado en modo sandbox`).
     - `Mecánico`: nombre asignado (editable inline o en drawer).
     - `Abierta`: duración transcurrida (`tabular-nums`, ej. `4h 20m`, `2d 3h`), alineada a la derecha.
     - `Acciones`: botones de texto/icono planos (`Historial`, `Presupuesto`, `Alerta`).
5. **Drawers laterales (`460px`, borde izquierdo `1px solid var(--border-strong)`, fondo `--bg-surface`, `box-shadow: none`)**:
   - **Drawer Historial del vehículo** (`GET /api/vehicles/{id}/history`): cabecera con matrícula y modelo + lista cronológica de intervenciones (fecha, km `tabular-nums`, piezas sustituidas, notas, importe).
   - **Drawer Crear presupuesto** (`POST /api/quotes`): descripción breve, partidas dinámicas (concepto + importe `tabular-nums`), total calculado en vivo, botón `Enviar presupuesto` que genera y permite copiar el enlace `/aprobar/:token`.
   - **Drawer Alerta preventiva** (`POST /api/reminders`): selector de componente (`Pastillas de freno`, `Neumáticos`, `Batería`, `Correa`, `Aceite`, `Otro`), nota de desgaste, accesos rápidos de fecha (`+6 meses`, `+12 meses` o fecha manual), botón `Programar aviso`.

#### Vista 2: `Citas` (Agenda diaria y capacidad)
- Cabecera con selector de fecha + indicador compacto de capacidad diaria (`4 / 8 plazas`, `tabular-nums`).
- Fila de alta rápida sobre el lienzo: `Fecha`, `Hora`, `Cliente`, `Matrícula / Modelo`, `Servicio`, botón `Agendar cita` (`POST /api/appointments`).
- Lista plana ordenada por hora (`09:00`, `10:30`, `12:00` en `tabular-nums`) con cambio de estado inline (`solicitada`, `confirmada`, `en_taller`, `cancelada`).

#### Vista 3: `Clientes` (Directorio de clientes y flota)
- Campo de búsqueda instantánea (`Nombre, teléfono o matrícula`).
- Filas planas con `1px` hairline: `Cliente`, `Contacto` (teléfono + badge discreto `Telegram` si tiene `telegram_chat_id`), `Vehículos` (matrículas clicables en mono), `Visitas` (`tabular-nums`), acción `Ver historial` (abre el mismo Drawer de historial).

#### Vista 4: `Presupuestos` (Seguimiento de aprobaciones)
- Filtros por estado (`Todos`, `Pendiente`, `Aprobado`, `Rechazado`).
- Filas planas: `Vehículo / Cliente`, `Resumen`, `Importe` (derecha, `tabular-nums`), `Estado` (badge semántico), `Acciones` (`Copiar enlace` y `Abrir vista cliente` -> `/aprobar/:token`).

#### Vista 5: `Preventivo` (Recordatorios recurrentes)
- Cabecera con acción secundaria `Ejecutar avisos vencidos` (`POST /api/reminders/dispatch-due`).
- Filas planas: `Componente`, `Vehículo`, `Cliente`, `Nota técnica`, `Fecha aviso` (`tabular-nums`), `Estado` (`Programado` / `Enviado`).

#### Vista 6: `Automatización` (Chatbot Python + Log n8n/Telegram)
- **Flujo asimétrico abierto** (`display: grid; grid-template-columns: 44% 1fr; gap: 48px;` — sin muro vertical ni tarjetas anidadas):
  - **Izquierda — Simulador de chatbot** (`POST /api/chatbot/message`):
    - 3 chips planos de prueba rápida (`Precio cambio de aceite`, `Horario del taller`, `Estado 4821-KLM`).
    - Hilo de mensajes limpio con líneas `1px`, input inferior y botón `Enviar`.
  - **Derecha — Registro de webhooks n8n / Telegram** (`GET /api/notifications`):
    - Botón `Probar webhook n8n` (`POST /api/integrations/n8n/test`).
    - Filas planas con `Hora` (`tabular-nums`), `Evento` (mono: `vehicle.status_changed`, `quote.created`, `vehicle.delivered`, `reminder.due`), `Destinatario`, `Estado` (`enviado` / `sandbox` / `error`).

#### Vista 7: `/aprobar/:token` (Vista pública de presupuesto para cliente)
- Ruta independiente sin barra de navegación interna.
- Top bar mínimo (`56px`, `1px` hairline): `APP_NAME` a la izquierda + toggle claro/oscuro a la derecha.
- Contenedor abierto centrado (`max-width: 560px`, padding `32px 20px`), optimizado para abrir desde Telegram en móvil con una sola mano:
  - `h1` corto (`Presupuesto de reparación`) + matrícula y modelo en una línea.
  - Desglose de partidas en filas planas con importes a la derecha (`tabular-nums`) y línea de total resaltada con `1px solid var(--ink-primary)`.
  - Campo opcional de 1 línea: `Comentario opcional`.
  - Dos botones claros (en móvil apilados o lado a lado con altura mínima `44px`):
    - Primario (`--accent`): `Aprobar presupuesto`
    - Secundario (`1px solid var(--border-strong)`): `Rechazar`
  - Tras responder (`POST /api/public/quotes/{token}/decision` o endpoint equivalente del backend), muestra estado final bloqueado sin formularios repetidos.

---

## 5. Tipografía, Alineación y Presupuestos de Texto

### 5.1 Escala tipográfica (Peso máximo `600`)
- **`h1` de vista**: `22px`, `font-weight: 600`, `line-height: 1.15`, `letter-spacing: -0.025em`.
- **`h2` de sección / drawer**: `16px`, `font-weight: 600`, `line-height: 1.25`, `letter-spacing: -0.015em`.
- **Cuerpo / celdas de tabla**: `14px`, `font-weight: 400–500`, `line-height: 1.45`.
- **Metadatos / cabeceras de tabla / labels**: `12px`, `font-weight: 500`, `line-height: 1.3`, **Sentence case** (prohibido `ALL-CAPS`).
- **Datos técnicos y numéricos**: `font-variant-numeric: tabular-nums` obligatorio en matrículas, kilómetros, precios (`€`), fechas, horas, contadores y tiempos abiertos.

### 5.2 Presupuestos estrictos de copy (Español, Sentence case)
Cumplimiento estricto de la regla NN/G (`<= 110` palabras visibles de interfaz por vista primaria):
- **`h1`**: `<= 4` palabras (ej. `Cola del taller`, `Agenda de citas`, `Presupuestos`).
- **Subtítulos**: omitir cuando el `h1` es evidente; si se usa, `<= 10` palabras en 1 línea.
- **Botones / CTAs**: `1–3` palabras, verbo en infinitivo (`Registrar entrada`, `Crear presupuesto`, `Agendar cita`, `Aprobar presupuesto`, `Probar webhook`).
- **Labels de formulario**: siempre **fuera** del input, `1–3` palabras (`Cliente`, `Teléfono`, `Matrícula`, `Modelo`). Placeholders solo como ejemplo de formato (`4821-KLM`), nunca instrucciones redundantes (`Introduce la matrícula aquí`).
- **Helper text**: `0` palabras por defecto.
- **Estados vacíos**: título `<= 5` palabras (`Sin vehículos en cola`) + 1 acción directa.
- **Errores inline**: `<= 10` palabras, 1 línea (`Indica una matrícula válida para registrar el vehículo.`).

---

## 6. Alineación de Componentes Frontend y Contrato API

Mapa de archivos y endpoints que implementará el worker `frontend` (alineado con `backend`):

| Archivo / Componente | Responsabilidad | Endpoints consumidos |
| --- | --- | --- |
| `src/config/brand.ts` | Constantes de marca (`APP_NAME = "Pitline"`) | — |
| `src/styles/tokens.css` | Tokens light/dark, tipografía, hairlines, reset | — |
| `src/api/client.ts` | Cliente HTTP tipado (`VITE_API_BASE_URL` o mismo origen `/api`) | Todos `/api/*` |
| `src/components/TopBar.tsx` | Header `56px`, nav con subrayado, toggle claro/oscuro | — |
| `src/components/StatusBadge.tsx` | Indicador semántico compacto (punto + etiqueta) | — |
| `src/components/Drawer.tsx` | Panel lateral `460px` sin sombra, cierre `Esc` | — |
| `src/views/WorkshopView.tsx` | Franja métricas, entrada rápida 4 campos, cola hairline | `GET /api/metrics/summary`, `GET /api/mechanics`, `GET /api/orders`, `POST /api/orders/quick-intake`, `PATCH /api/orders/{id}/status` |
| `src/components/VehicleHistoryDrawer.tsx` | Historial cronológico de vehículo | `GET /api/vehicles/{id}/history` |
| `src/components/QuoteDrawer.tsx` | Creación rápida de presupuesto + enlace público | `POST /api/quotes` |
| `src/components/ReminderDrawer.tsx` | Alta de alerta preventiva (`+6m` / `+12m`) | `POST /api/reminders` |
| `src/views/AppointmentsView.tsx` | Agenda diaria, capacidad y cambio de estado | `GET /api/appointments`, `POST /api/appointments`, `PATCH /api/appointments/{id}` |
| `src/views/CustomersView.tsx` | Directorio clientes y vehículos | `GET /api/customers`, `GET /api/vehicles` |
| `src/views/QuotesView.tsx` | Listado de presupuestos y copia de enlace | `GET /api/quotes` |
| `src/views/PreventiveView.tsx` | Alertas preventivas y disparo manual de vencidas | `GET /api/reminders`, `POST /api/reminders`, `POST /api/reminders/dispatch-due` |
| `src/views/AutomationView.tsx` | Simulador chatbot + registro webhooks n8n/Telegram | `POST /api/chatbot/message`, `GET /api/notifications`, `POST /api/integrations/n8n/test` |
| `src/views/PublicQuoteView.tsx` | Ruta pública `/aprobar/:token` (1 toque aceptar/rechazar) | `GET /api/public/quotes/{token}`, `POST /api/public/quotes/{token}/...` |

---

## 7. Colapso Responsive (`< 900px`) y Checklist QA

- **Móvil (`~390px`)**:
  - Top bar mantiene marca + toggle en primera línea y navegación con scroll horizontal limpio (`overflow-x: auto`, sin wrapping).
  - La barra de entrada rápida pasa a 1 columna (`gap: 12px`) con inputs de altura mínima `42px`.
  - Las filas de la cola del taller colapsan a bloque vertical limpio separado por hairline `1px` (sin tarjetas con sombra).
  - La vista `Automatización` colapsa de 2 columnas asimétricas a 1 columna vertical (`gap: 32px`).
  - Los drawers ocupan `100%` del ancho en móvil.
- **Verificación visual obligatoria**:
  - Comprobar escritorio (`>=1280px`) y móvil (`390px`) en **modo claro y modo oscuro**.
  - Verificar `0` botones cortados en 2 líneas, `0` sombras decorativas, `0` textos en mayúsculas sostenidas, contraste AA+ en todos los estados y `<= 110` palabras de chrome por vista.
