# Metodología de Trabajo Multi-Agente — Pitline

Adaptación de la metodología de [`BauDahn/claude-central`](https://github.com/BauDahn/claude-central) para **Pitline**, combinando **Antigravity + Swarm**, delegación de implementación pesada a **Codex**, y coordinación asíncrona entre varias máquinas mediante **GitHub Issues** (preparada para sumar a un segundo desarrollador como Marcgui en cualquier momento).

---

## 1. Principios fundamentales

1. **GitHub es la única fuente de verdad compartida** entre máquinas y sesiones:
   - El issue **`🛰 Estado del equipo`** (etiqueta `equipo-estado`) concentra el estado en vivo de cada máquina/agente (un comentario por máquina, actualizado con `scripts/equipo.py publicar`) y los avisos rápidos entre máquinas.
   - Cada tarea se rastrea en un issue con etiqueta `maquina:<nombre>` (cuando se asigna a una máquina concreta) o por área (`[Infra]`, `[Diseño]`, `[Backend]`, `[Automatización]`, `[Frontend]`, `[QA]`).
2. **Regla 1 issue = 1 rama = 1 PR**:
   - No se mezclan cambios de distintos issues en una misma rama.
   - Convención de ramas: `feat/<num-issue>-descripcion-corta`, `fix/<num-issue>-descripcion-corta`, `chore/<num-issue>-descripcion-corta`.
   - Cada PR referencia el issue (`Closes #<num>`) y pasa por revisión (`revisor`) y tests antes de fusionarse en `main`.
3. **Propiedad estricta de archivos en paralelo**:
   - Cuando varios agentes trabajan a la vez en Swarm o en varias máquinas, cada uno tiene carpetas exclusivas (`backend/`, `frontend/`, `docs/`, `agentes/`, etc.) para evitar conflictos de fusión.
4. **Delegación a Codex para código pesado**:
   - El orquestador y los agentes especialistas delegan la escritura de código repetitivo o extenso a **Codex** con prompts acotados (archivos objetivo, criterio de «hecho» y comando de verificación).
   - El agente propietario revisa el diff, ejecuta los tests (`pytest`, `npm run build`) y valida antes de cerrar la tarea.

---

## 2. Roles de agentes (`agentes/roles/`)

Todos los roles heredan las reglas comunes de [`agentes/roles/_comun.md`](../agentes/roles/_comun.md):

| Rol | Archivo | Responsabilidad |
|---|---|---|
| **Orquestador** | [`agentes/roles/orquestador.md`](../agentes/roles/orquestador.md) | Divide el trabajo en issues/slices sin solapamiento, coordina Swarm y máquinas, revisa entregas y decide merges. |
| **Backend** | [`agentes/roles/backend.md`](../agentes/roles/backend.md) | FastAPI, SQLAlchemy, modelos, endpoints `/api/...`, chatbot Python, webhooks n8n/Telegram y suite `pytest`. |
| **Frontend** | [`agentes/roles/frontend.md`](../agentes/roles/frontend.md) | React + Vite + TypeScript siguiendo `docs/DESIGN_SPEC.md`, modo claro/oscuro, vista pública `/aprobar/:token`. |
| **Revisor** | [`agentes/roles/revisor.md`](../agentes/roles/revisor.md) | Revisa PRs, contratos API ↔ Frontend, tests, regresión visual y cumplimiento de `DESIGN_SPEC.md`. |
| **Seguridad** | [`agentes/roles/seguridad.md`](../agentes/roles/seguridad.md) | Revisa tokens públicos de presupuestos, validación de entrada, webhooks, secretos en `.env` y hardening Docker. |

---

## 3. Flujo con `scripts/equipo.py`

El script [`scripts/equipo.py`](../scripts/equipo.py) (adaptado de `agentes/bin/equipo` de `claude-central`) sincroniza el estado local con GitHub usando la CLI oficial `gh` autenticada (`gh auth login`).

### Configuración inicial en una máquina

```bash
python3 scripts/equipo.py init \
  --maquina adrian-pc \
  --rol orquestador \
  --repo PoliAdrian/Pitline \
  --dir "$(pwd)"
```

Esto crea `equipo.conf` (ignorado por Git), asegura las etiquetas `equipo-estado` y `maquina:adrian-pc`, localiza o crea el issue `🛰 Estado del equipo` y publica el primer estado.

### Comandos diarios

```bash
# Publicar estado actual (rama, cambios locales, último commit)
python3 scripts/equipo.py publicar

# Ver estado de todas las máquinas, issues abiertos por máquina y PRs
python3 scripts/equipo.py ver

# Ver issues asignados a esta máquina
python3 scripts/equipo.py mias

# Asignar un nuevo issue a otra máquina
python3 scripts/equipo.py asignar marcgui-laptop "[Frontend] Ajustar vista móvil de citas" --cuerpo "Revisar tabla en < 640px"

# Enviar un aviso rápido a otra máquina (o a "todos") en el issue de estado
python3 scripts/equipo.py avisar marcgui-laptop "API /api/quotes ya lista en main"

# Leer mensajes nuevos dirigidos a esta máquina
python3 scripts/equipo.py mensajes
```

---

## 4. Cómo se incorpora un segundo desarrollador (ej. Marcgui)

1. **Clonar el repositorio y configurar credenciales**:
   ```bash
   git clone git@github.com:PoliAdrian/Pitline.git
   cd Pitline
   gh auth login
   ```
2. **Registrar su máquina como miembro**:
   ```bash
   python3 scripts/equipo.py init \
     --maquina marcgui-laptop \
     --rol miembro \
     --repo PoliAdrian/Pitline \
     --dir "$(pwd)"
   ```
3. **Ver el estado del proyecto y tomar un issue**:
   ```bash
   python3 scripts/equipo.py ver
   python3 scripts/equipo.py mias
   ```
4. **Trabajar siguiendo 1 issue = 1 rama = 1 PR**:
   - Crear rama desde `main` actualizado (`git checkout -b feat/<num>-<slug>`).
   - Ejecutar `python3 scripts/equipo.py publicar` al iniciar y al terminar bloques de trabajo.
   - Abrir PR contra `main` mencionando `Closes #<num>` y avisar con `python3 scripts/equipo.py avisar adrian-pc "PR #<n> listo para revisión"`.

---

## 5. Delegación estructurada a Codex

Cuando un agente delega trabajo a Codex:
1. Define un alcance pequeño y autocontenido (1 módulo o 1 pantalla).
2. Indica explícitamente qué archivos puede tocar y cuáles NO.
3. Incluye el criterio de aceptación y el comando exacto de verificación (`pytest`, `npm run build`, etc.).
4. Revisa el resultado antes de hacer commit y nunca delega secretos ni credenciales reales.
