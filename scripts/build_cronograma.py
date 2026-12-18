"""Builds docs/plan/CRONOGRAMA.html from CRONOGRAMA.md, keeping the page's own styles.

Usage: python scripts/build_cronograma.py [--check]
"""

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "CRONOGRAMA.md"
TARGET = ROOT / "docs" / "plan" / "CRONOGRAMA.html"
COLORS = {
    "Tronco y datos": "#3b3f9e",
    "API del Core": "#0f8b8d",
    "Motor de IA": "#6a4fd6",
    "Seguridad": "#15803d",
    "Interfaz": "#b4570a",
    "Producto": "#a61e3a",
    "Cierre": "#4b5563",
}
FILTER_SCRIPT = """<script>(function(){var b=document.querySelectorAll("#filters button"),\
s=document.querySelectorAll("#fases section");b.forEach(function(x){x.addEventListener("click",\
function(){b.forEach(function(y){y.classList.remove("on")});x.classList.add("on");\
var k=x.getAttribute("data-b");s.forEach(function(p){\
p.style.display=(k==="*"||p.getAttribute("data-b")===k)?"":"none"})})})})();</script>"""


def inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)
    return re.sub(r"\[([^\]]+)\]\((#[^)]+)\)", r'<a href="\2">\1</a>', text)


def bullets(text: str, css: str = "") -> str:
    items = []
    for mark, item in re.findall(r"^- (\[[ x]\] )?(.+)$", text, flags=re.M):
        items.append(f"<li>{'✅ ' if mark == '[x] ' else ''}{inline(item)}</li>")
    return f"<ul{css}>{''.join(items)}</ul>"


def table(text: str) -> str:
    rows = [line.strip("| ").split(" | ") for line in text.splitlines() if line.startswith("|")]
    head = "".join(f"<th>{inline(cell)}</th>" for cell in rows[0])
    body = "".join(
        "<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in row) + "</tr>" for row in rows[2:]
    )
    return f'<div class="tw"><table><tr>{head}</tr>{body}</table></div>'


def section(source: str, title: str) -> str:
    """Text of a level-2 section, without its heading."""
    match = re.search(rf"^## {re.escape(title)}\n(.*?)(?=^## |\Z)", source, flags=re.M | re.S)
    if match is None:
        raise ValueError(f"Missing section: {title}")
    return match[1]


def parse_phase(number: str, title: str, text: str) -> dict:
    week, block = re.search(r"\*\*Semana:\*\* (\d+) · \*\*Bloque:\*\* (.+)", text).groups()
    parts = dict(re.findall(r"^\*\*([^*]+)\*\*\n\n(.*?)(?=^\*\*|^---|\Z)", text, flags=re.M | re.S))
    tasks = re.findall(r"^- \[([ x])\]", parts["Tareas"], flags=re.M)
    return {
        "id": f"fase-{number.lower()}",
        "number": number,
        "title": title,
        "week": week,
        "block": block,
        "goal": re.search(r"\*\*Objetivo\.\*\* (.+)", text)[1],
        "requirements": re.search(r"\*\*Requisitos del HOR:\*\* (.+)", text)[1],
        "done": all(mark == "x" for mark in tasks),
        "parts": parts,
    }


def render_phase(phase: dict) -> str:
    parts = phase["parts"]
    state = " · ✅ Hecha" if phase["done"] else ""
    return (
        f'<section class="phase" id="{phase["id"]}" data-b="{phase["block"]}" '
        f'style="--c:{COLORS[phase["block"]]}"><div class="head">'
        f'<span class="num">Fase {phase["number"]}</span><h3>{inline(phase["title"])}</h3>'
        f'<span class="meta">Semana {phase["week"]} · {phase["block"]}{state}</span></div>'
        f"<p>{inline(phase['goal'])}</p>"
        f'<div class="cols"><div><h4>Tareas</h4>{bullets(parts["Tareas"])}</div>'
        f"<div><h4>Criterios de salida</h4>{bullets(parts['Criterios de salida'])}"
        f"<h4>No hacer (YAGNI)</h4>{bullets(parts['No hacer (YAGNI)'], ' class="no"')}"
        "</div></div>"
        f"<h4>Archivos esperados</h4>{bullets(parts['Archivos esperados'])}"
        f'<div class="req"><b>Requisitos del HOR:</b> {inline(phase["requirements"])}</div>'
        "</section>"
    )


def render_timeline(phases: list[dict]) -> str:
    links = "".join(
        f'<a href="#{p["id"]}" style="background:{COLORS[p["block"]]}" '
        f'title="Fase {p["number"]}: {html.escape(p["title"])}">'
        f"{p['number']}{'✓' if p['done'] else ''}</a>"
        for p in phases
    )
    legend = "".join(f'<span><i style="background:{c}"></i>{b}</span>' for b, c in COLORS.items())
    buttons = "".join(f'<button data-b="{block}">{block}</button>' for block in COLORS)
    return (
        f'<section id="linea"><h2>Línea de tiempo</h2><div class="timeline">{links}</div>'
        f'<div class="legend">{legend}</div><div class="filters" id="filters">'
        f'<button class="on" data-b="*">Todas</button>{buttons}</div></section>'
    )


def build(source: str, current_page: str) -> str:
    head = current_page[: current_page.index("<body>")]
    found = re.findall(r"^## Fase (\d+S?) — (.+?)\n(.*?)(?=^## |\Z)", source, flags=re.M | re.S)
    phases = [parse_phase(*match) for match in found]
    head = re.sub(r"repeat\(\d+,1fr\);gap:4px", f"repeat({len(phases)},1fr);gap:4px", head)
    done = sum(phase["done"] for phase in phases)
    nav = "".join(
        f'<a href="#{anchor}">{label}</a>'
        for anchor, label in [
            ("resumen", "Resumen"),
            ("linea", "Línea de tiempo"),
            ("hitos", "Hitos"),
            ("fases", "Fases"),
            ("fuera", "Fuera del plan"),
            ("riesgos", "Riesgos"),
        ]
    )
    chips = "".join(
        f'<span class="chip">{text}</span>'
        for text in [
            f"{len(phases)} semanas",
            f"{done} de {len(phases)} fases hechas",
            "Core Django + DRF",
            "Motor de IA FastAPI",
            "Local-first · open source",
        ]
    )
    return (
        f'{head}<body><header class="top"><div class="wrap">'
        "<h1>Cronograma por fases · tale-crafter</h1>"
        f"<p>{len(phases)} fases de una semana. Generado a partir de CRONOGRAMA.md.</p>"
        f'<div class="chips">{chips}</div></div></header>'
        f'<nav class="bar"><div class="wrap">{nav}</div></nav><div class="wrap">'
        f'<section id="resumen"><h2>Resumen</h2>{bullets(section(source, "Resumen"))}</section>'
        f"{render_timeline(phases)}"
        f'<section id="hitos"><h2>Hitos</h2>{table(section(source, "Hitos"))}</section>'
        f'<div id="fases">{"".join(render_phase(phase) for phase in phases)}</div>'
        f'<section id="fuera"><h2>Fuera de este plan</h2>'
        f"{table(section(source, 'Fuera de este plan'))}</section>"
        f'<section id="riesgos"><h2>Riesgos del plan</h2>'
        f"{table(section(source, 'Riesgos del plan'))}</section></div>"
        f"{FILTER_SCRIPT}</body></html>\n"
    )


def main() -> int:
    current = TARGET.read_text("utf-8")
    page = build(SOURCE.read_text("utf-8"), current)
    if "--check" in sys.argv:
        if page != current:
            print("docs/plan/CRONOGRAMA.html está desactualizado: ejecuta `make docs`")
            return 1
        return 0
    TARGET.write_text(page, "utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
