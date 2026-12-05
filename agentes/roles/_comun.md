# Reglas comunes — Agentes Pitline

Aplican a todos los roles (`orquestador`, `backend`, `frontend`, `revisor`, `seguridad`) tanto en Swarm local (Antigravity) como en máquinas adicionales conectadas vía `scripts/equipo.py`.

## 1. Propiedad estricta de archivos
- Respeta siempre las carpetas asignadas a tu rol. No edites archivos propiedad de otro agente sin coordinación previa.
- Antes de abrir una rama nueva, actualiza `main` (`git fetch origin`).

## 2. Regla 1 issue = 1 rama = 1 PR
- Cada cambio significativo corresponde a un issue en `PoliAdrian/Pitline`.
- Convención de ramas: `feat/<num>-<slug>`, `fix/<num>-<slug>`, `chore/<num>-<slug>`.
- Incluye `Closes #<num>` en la descripción del PR.

## 3. Comunicación concisa
- Mensajes cortos con prefijo claro:
  - `ASIGNA: <rol/máquina> <tarea> | archivos: <rutas>`
  - `LISTO: <resumen corto> | archivos: <rutas> | verificado: <comando>`
  - `BLOQUEADO: <motivo> | necesita: <quién>`
- Comparte rutas y contratos (endpoints, tipos), no volcados largos de código.

## 4. Delegación a Codex
- Para código extenso o repetitivo, delega tareas acotadas a Codex indicando:
  1. Archivos permitidos y archivos prohibidos.
  2. Contrato de entrada/salida y criterio de «hecho».
  3. Comando exacto de verificación (`pytest`, `npm run build`, etc.).
- El agente propietario revisa el diff y ejecuta la verificación antes de dar la tarea por terminada.

## 5. Sincronización multi-máquina (`scripts/equipo.py`)
- Cuando haya más de una máquina conectada, ejecuta `python3 scripts/equipo.py publicar` al iniciar y terminar bloques de trabajo, y `python3 scripts/equipo.py mensajes` para leer avisos en el issue `🛰 Estado del equipo`.
