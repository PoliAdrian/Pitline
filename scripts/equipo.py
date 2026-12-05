#!/usr/bin/env python3
"""equipo.py — Coordina varias máquinas y agentes de Pitline a través de GitHub Issues.

Adaptado de BauDahn/claude-central (agentes/bin/equipo).

Estado compartido en GitHub:
  - Un issue "🛰 Estado del equipo" (label `equipo-estado`): cada máquina edita SU
    propio comentario con rama, cambios pendientes y último commit.
  - Asignaciones: issues con label `maquina:<nombre>`.
  - Mensajes entre máquinas: comentarios dirigidos en el issue de estado.

Uso:
  python3 scripts/equipo.py init --maquina <nombre> --rol orquestador|miembro --repo PoliAdrian/Pitline --dir <ruta>
  python3 scripts/equipo.py publicar
  python3 scripts/equipo.py ver
  python3 scripts/equipo.py asignar <maquina> "título" [--cuerpo "..."]
  python3 scripts/equipo.py mias
  python3 scripts/equipo.py avisar <maquina|todos> "mensaje"
  python3 scripts/equipo.py mensajes [--todos]

Requisitos:
  - GitHub CLI (`gh`) instalado y autenticado (`gh auth login`) con acceso al repo.
  - Configuración guardada por defecto en `./equipo.conf` (o `EQUIPO_CONF`).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONF = Path(os.environ.get("EQUIPO_CONF", ROOT / "equipo.conf"))
VISTO = Path(os.environ.get("EQUIPO_VISTO", ROOT / ".equipo-visto.json"))
LABEL_ESTADO = "equipo-estado"
TITULO_ESTADO = "🛰 Estado del equipo"


def require_gh() -> None:
    if not shutil.which("gh"):
        sys.exit(
            "equipo: no se encontró el comando `gh` (GitHub CLI). "
            "Instálalo (https://cli.github.com/) y ejecuta `gh auth login`."
        )


def conf_opcional() -> dict[str, str]:
    try:
        data: dict[str, str] = {}
        for line in CONF.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                data[k.strip()] = os.path.expanduser(v.strip())
        return data
    except OSError:
        return {}


def conf() -> dict[str, str]:
    if not CONF.exists():
        sys.exit(
            f"equipo: falta {CONF}. Ejecuta:\n"
            "  python3 scripts/equipo.py init --maquina <nombre> "
            "--rol orquestador|miembro --repo PoliAdrian/Pitline --dir ."
        )
    d = conf_opcional()
    for k in ("MAQUINA", "ROL", "REPO"):
        if not d.get(k):
            sys.exit(f"equipo: falta {k} en {CONF}")
    return d


def sh(cmd: list[str], cwd: str | None = None, check: bool = False) -> str:
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        sys.exit(f"equipo: falló {' '.join(cmd[:4])}…: {r.stderr.strip()[:300]}")
    return r.stdout.strip()


def gh_json(args: list[str], repo: str):
    require_gh()
    out = sh(["gh"] + args + ["-R", repo], check=True)
    return json.loads(out or "[]")


def api(path: str, method: str = "GET", **fields: str):
    require_gh()
    cmd = ["gh", "api", path, "-X", method]
    for k, v in fields.items():
        cmd += ["-f", f"{k}={v}"]
    out = sh(cmd, check=True)
    return json.loads(out) if out else None


def api_lista(path: str) -> list[dict]:
    require_gh()
    out = sh(["gh", "api", path, "--paginate"], check=True)
    if not out:
        return []
    chunks = re.split(r"\]\s*\[", out.strip()[1:-1])
    return [x for chunk in chunks if chunk for x in json.loads(f"[{chunk}]")]


def issue_estado(repo: str, crear: bool = True) -> int | None:
    fijo = conf_opcional().get("ISSUE")
    if fijo:
        return int(fijo)
    lst = gh_json(
        ["issue", "list", "--label", LABEL_ESTADO, "--state", "open", "--json", "number"],
        repo,
    )
    if lst:
        return int(lst[0]["number"])
    if not crear:
        return None
    sh(["gh", "label", "create", LABEL_ESTADO, "-R", repo, "--color", "5319e7", "--force"])
    url = sh(
        [
            "gh",
            "issue",
            "create",
            "-R",
            repo,
            "--title",
            TITULO_ESTADO,
            "--label",
            LABEL_ESTADO,
            "--body",
            "Cada máquina o agente del equipo mantiene aquí su estado "
            "(un comentario por máquina actualizado con `scripts/equipo.py publicar`). "
            "Los avisos entre máquinas también se publican aquí. No cerrar ni borrar.",
        ],
        check=True,
    )
    n = int(url.rstrip("/").split("/")[-1])
    if CONF.exists():
        CONF.write_text(CONF.read_text(encoding="utf-8").rstrip("\n") + f"\nISSUE={n}\n", encoding="utf-8")
    return n


def marca(maquina: str) -> str:
    return f"<!-- equipo:estado:{maquina} -->"


def estado_local(c: dict[str, str]) -> str:
    m = c["MAQUINA"]
    lineas = [
        f"{marca(m)}\n### 🖥 {m} · {c['ROL']} · {time.strftime('%d/%m %H:%M')}",
        f"- host `{socket.gethostname()}` · git `{sh(['git', 'config', 'user.name']) or '?'}`",
    ]
    d = c.get("DIR")
    if d and Path(d).is_dir():
        rama = sh(["git", "branch", "--show-current"], cwd=d) or "(detached)"
        cambios = len([l for l in sh(["git", "status", "--porcelain"], cwd=d).splitlines() if l.strip()])
        ult = sh(["git", "log", "-1", "--format=%h %s (%cr)"], cwd=d) or "sin commits"
        lineas.append(f"- rama `{rama}` · cambios sin commit: `{cambios}`")
        lineas.append(f"- último commit: {ult}")
    return "\n".join(lineas)


def cmd_init(a: argparse.Namespace) -> None:
    require_gh()
    previo = conf_opcional().get("ISSUE") if conf_opcional().get("REPO") == a.repo else None
    dir_abs = str(Path(a.dir).resolve())
    CONF.write_text(
        f"# Config local de scripts/equipo.py (no versionar)\n"
        f"MAQUINA={a.maquina}\n"
        f"ROL={a.rol}\n"
        f"REPO={a.repo}\n"
        f"DIR={dir_abs}\n"
        + (f"ISSUE={previo}\n" if previo else ""),
        encoding="utf-8",
    )
    for nombre, color in ((LABEL_ESTADO, "5319e7"), (f"maquina:{a.maquina}", "0e8a16")):
        sh(["gh", "label", "create", nombre, "-R", a.repo, "--color", color, "--force"])
    n = issue_estado(a.repo)
    print(f"equipo: configurado {a.maquina} ({a.rol}) en {a.repo}; issue de estado #{n}")
    cmd_publicar(None)


def cmd_publicar(_: argparse.Namespace | None) -> None:
    c = conf()
    n = issue_estado(c["REPO"])
    cuerpo = estado_local(c)
    coms = api_lista(f"repos/{c['REPO']}/issues/{n}/comments")
    mio = next((x for x in coms if marca(c["MAQUINA"]) in x["body"]), None)
    if mio:
        api(f"repos/{c['REPO']}/issues/comments/{mio['id']}", "PATCH", body=cuerpo)
    else:
        api(f"repos/{c['REPO']}/issues/{n}/comments", "POST", body=cuerpo)
    print(f"equipo: estado de {c['MAQUINA']} publicado en #{n}")


def cmd_ver(_: argparse.Namespace) -> None:
    c = conf()
    n = issue_estado(c["REPO"], crear=False)
    if n:
        coms = api_lista(f"repos/{c['REPO']}/issues/{n}/comments")
        estados = [x for x in coms if "<!-- equipo:estado:" in x["body"]]
        print(f"# Máquinas (issue #{n})\n")
        for x in estados:
            ts = time.mktime(time.strptime(x["updated_at"], "%Y-%m-%dT%H:%M:%SZ"))
            edad = max(0.0, (time.time() - ts + time.timezone) / 60)
            texto = re.sub(r"<!--.*?-->\n?", "", x["body"]).strip()
            print(f"{texto}\n  _(actualizado hace {edad:.0f} min)_\n")

    issues = gh_json(
        ["issue", "list", "--state", "open", "--json", "number,title,labels,updatedAt", "--limit", "100"],
        c["REPO"],
    )
    por: dict[str, list[dict]] = {}
    for i in issues:
        labs = [l["name"] for l in i["labels"]]
        if LABEL_ESTADO in labs:
            continue
        maq = next((l.split(":", 1)[1] for l in labs if l.startswith("maquina:")), "sin asignar")
        por.setdefault(maq, []).append(i)
    print("# Issues abiertos por máquina")
    for maq, lst in sorted(por.items()):
        print(f"- **{maq}**: " + "; ".join(f"#{i['number']} {i['title']}" for i in lst))

    prs = gh_json(
        ["pr", "list", "--state", "open", "--json", "number,title,headRefName,author,isDraft,reviewDecision"],
        c["REPO"],
    )
    print("\n# PRs abiertos")
    for p in prs or []:
        extra = (", borrador" if p["isDraft"] else "") + (
            f", {p['reviewDecision']}" if p.get("reviewDecision") else ""
        )
        print(f"- #{p['number']} {p['title']} ({p['headRefName']}, {p['author']['login']}{extra})")
    if not prs:
        print("- ninguno")


def cmd_asignar(a: argparse.Namespace) -> None:
    c = conf()
    require_gh()
    sh(["gh", "label", "create", f"maquina:{a.maquina}", "-R", c["REPO"], "--color", "0e8a16", "--force"])
    url = sh(
        [
            "gh",
            "issue",
            "create",
            "-R",
            c["REPO"],
            "--title",
            a.titulo,
            "--label",
            f"maquina:{a.maquina}",
            "--body",
            (a.cuerpo or "") + f"\n\n_Asignado por {c['MAQUINA']} con `scripts/equipo.py asignar`._",
        ],
        check=True,
    )
    print(url)


def cmd_mias(_: argparse.Namespace) -> None:
    c = conf()
    issues = gh_json(
        ["issue", "list", "--state", "open", "--label", f"maquina:{c['MAQUINA']}", "--json", "number,title,url"],
        c["REPO"],
    )
    for i in issues:
        print(f"#{i['number']} {i['title']}  {i['url']}")
    if not issues:
        print("equipo: no tienes issues abiertos asignados")


def cmd_avisar(a: argparse.Namespace) -> None:
    c = conf()
    n = issue_estado(c["REPO"])
    api(
        f"repos/{c['REPO']}/issues/{n}/comments",
        "POST",
        body=f"<!-- equipo:msg:{a.para} -->\n**{c['MAQUINA']} → {a.para}:** {a.mensaje}",
    )
    print(f"equipo: mensaje enviado a {a.para}")


def cmd_mensajes(a: argparse.Namespace) -> None:
    c = conf()
    n = issue_estado(c["REPO"], crear=False)
    if not n:
        print("equipo: no hay issue de estado todavía")
        return
    visto = json.loads(VISTO.read_text(encoding="utf-8")) if VISTO.exists() else {}
    ultimo = int(visto.get(str(n), 0))
    nuevos = []
    for x in api_lista(f"repos/{c['REPO']}/issues/{n}/comments"):
        m = re.match(r"<!-- equipo:msg:(\S+) -->", x["body"])
        if m and m.group(1) in (c["MAQUINA"], "todos") and (a.todos or x["id"] > ultimo):
            nuevos.append(x)
    for x in nuevos:
        texto = re.sub(r"<!--.*?-->\n?", "", x["body"]).strip()
        print(f"{texto}  ({x['created_at'][11:16]} UTC)")
    if not nuevos:
        print("equipo: sin mensajes nuevos")
    if nuevos and not a.todos:
        visto[str(n)] = max(x["id"] for x in nuevos)
        VISTO.parent.mkdir(parents=True, exist_ok=True)
        VISTO.write_text(json.dumps(visto, indent=2), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(
        prog="equipo.py",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    s = ap.add_subparsers(dest="cmd", required=True)

    p = s.add_parser("init", help="Configura esta máquina en equipo.conf")
    p.add_argument("--maquina", required=True)
    p.add_argument("--rol", choices=["orquestador", "miembro"], required=True)
    p.add_argument("--repo", required=True)
    p.add_argument("--dir", default=".")
    p.set_defaults(f=cmd_init)

    s.add_parser("publicar", help="Publica el estado local en el issue de estado").set_defaults(f=cmd_publicar)
    s.add_parser("ver", help="Muestra máquinas, issues por máquina y PRs").set_defaults(f=cmd_ver)

    p = s.add_parser("asignar", help="Crea un issue asignado a una máquina")
    p.add_argument("maquina")
    p.add_argument("titulo")
    p.add_argument("--cuerpo")
    p.set_defaults(f=cmd_asignar)

    s.add_parser("mias", help="Lista issues abiertos asignados a esta máquina").set_defaults(f=cmd_mias)

    p = s.add_parser("avisar", help="Publica un mensaje dirigido a otra máquina o a todos")
    p.add_argument("para")
    p.add_argument("mensaje")
    p.set_defaults(f=cmd_avisar)

    p = s.add_parser("mensajes", help="Muestra mensajes nuevos dirigidos a esta máquina")
    p.add_argument("--todos", action="store_true")
    p.set_defaults(f=cmd_mensajes)

    args = ap.parse_args()
    args.f(args)


if __name__ == "__main__":
    main()
