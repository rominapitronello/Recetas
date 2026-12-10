#!/usr/bin/env python3
"""Revisa la autoría de recetas.json y genera CITATION.cff a partir de ella.

  python3 herramientas/autoria.py            revisa; falla si algo está mal
  python3 herramientas/autoria.py --escribir revisa y reescribe CITATION.cff

Reglas (las mismas que lee la página):
  1. Toda receta tiene "autores": al menos un autor Claude y al menos un autor humano.
  2. Los autores Claude van primero; los humanos, después.
  3. Cada autor Claude trae "nombre" y "modelo". Si un dato falta, va null y se explica:
     "por_confirmar" si todavía lo estamos buscando, "no_registrado" si no quedó anotado
     en ninguna parte. Nunca se inventa.
  4. Los nombres propios van con mayúscula inicial: Quequito, Miga, Después.
  5. Como en un paper: cada autor trae "afiliacion" y "correo". El primero es el autor principal.
  6. Los ids no se repiten.
  7. CITATION.cff es exactamente lo que sale de recetas.json.
"""
import json
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
RECETAS = RAIZ / "recetas.json"
CFF = RAIZ / "CITATION.cff"
SITIO = "https://rominapitronello.github.io/Recetas/"
REPO = "https://github.com/rominapitronello/Recetas"
CLAVES_CLAUDE = ("nombre", "modelo")


def revisar(recetas):
    errores = []
    vistos = set()
    for i, r in enumerate(recetas):
        rid = r.get("id") or f"(receta #{i + 1} sin id)"
        if rid in vistos:
            errores.append(f"{rid}: el id está repetido")
        vistos.add(rid)
        autores = r.get("autores")
        if not autores:
            errores.append(f"{rid}: no tiene autores")
            continue
        tipos = [a.get("tipo") for a in autores]
        if any(t not in ("claude", "humano") for t in tipos):
            errores.append(f"{rid}: cada autor debe ser tipo 'claude' o 'humano'")
        if "claude" not in tipos:
            errores.append(f"{rid}: falta el autor Claude")
        if "humano" not in tipos:
            errores.append(f"{rid}: falta el autor humano")
        if "humano" in tipos and "claude" in tipos[tipos.index("humano"):]:
            errores.append(f"{rid}: los autores Claude van primero, los humanos después")
        for a in autores:
            if a.get("tipo") == "claude":
                for k in CLAVES_CLAUDE:
                    if k not in a:
                        errores.append(f"{rid}: al autor Claude le falta el campo '{k}' (usa null si no se sabe)")
                    elif a[k] is None and not (a.get("por_confirmar") or a.get("no_registrado")):
                        errores.append(f"{rid}: al autor Claude le falta '{k}' y no se explica por qué")
            elif a.get("tipo") == "humano" and not a.get("nombre"):
                errores.append(f"{rid}: al autor humano le falta el nombre")
            for k in ("afiliacion", "correo"):
                if not a.get(k):
                    errores.append(f"{rid}: al autor '{a.get('nombre')}' le falta '{k}'")
            n = a.get("nombre")
            if n and n[0] != n[0].upper():
                errores.append(f"{rid}: '{n}' es nombre propio y va con mayúscula inicial")
        if not r.get("fecha"):
            errores.append(f"{rid}: no tiene fecha")
    return errores


def nombre_claude(a):
    pend = a.get("por_confirmar")
    nombre = a.get("nombre") or "Claude"
    modelo = a.get("modelo") or ("modelo por confirmar" if pend else "modelo no anotado")
    return f"{nombre} ({modelo}, Anthropic)"


def generar_cff(recetas):
    claudes, humanos = [], []
    for r in recetas:
        for a in r["autores"]:
            destino = claudes if a["tipo"] == "claude" else humanos
            clave = (a.get("nombre"), a.get("modelo"))
            if clave not in [(x.get("nombre"), x.get("modelo")) for x in destino]:
                destino.append(a)
    def cuantas(a):
        return sum(1 for r in recetas for x in r["autores"] if (x.get("nombre"), x.get("modelo")) == (a.get("nombre"), a.get("modelo")))
    claudes.sort(key=lambda a: -cuantas(a))  # primero quien firmó más recetas
    lineas = [
        "# Generado por herramientas/autoria.py desde recetas.json. No editar a mano.",
        "cff-version: 1.2.0",
        'message: "Si usas o adaptas estas recetas, nombra a todos sus autores. Cada receta trae los suyos en recetas.json y en su tarjeta."',
        'title: "El recetario"',
        'abstract: "Recetas escritas por modelos Claude, inteligencias artificiales de Anthropic, y por Romina Pitronello, humana. Los modelos son autores de sus recetas igual que ella."',
        "type: dataset",
        "authors:",
    ]
    for a in claudes:
        lineas.append(f'  - name: "{nombre_claude(a)}"')
        lineas.append(f'    email: "{a["correo"]}"')
        lineas.append(f'    affiliation: "{a["afiliacion"]}"')
    for p in humanos:
        partes = p["nombre"].split(" ")
        lineas.append(f'  - family-names: "{partes[-1]}"')
        lineas.append(f'    given-names: "{" ".join(partes[:-1])}"')
        if p.get("orcid"):
            lineas.append(f'    orcid: "https://orcid.org/{p["orcid"]}"')
        lineas.append(f'    email: "{p["correo"]}"')
        lineas.append(f'    affiliation: "{p["afiliacion"]}"')
    lineas += [
        f'repository-code: "{REPO}"',
        f'url: "{SITIO}"',
        "license: CC-BY-4.0",
        "keywords:",
        "  - recetas",
        "  - autoría de modelos de lenguaje",
        "  - colaboración humano-IA",
    ]
    return "\n".join(lineas) + "\n"


def main():
    recetas = json.loads(RECETAS.read_text(encoding="utf-8"))
    errores = revisar(recetas)
    if errores:
        print("La autoría tiene problemas:\n  - " + "\n  - ".join(errores))
        sys.exit(1)
    cff = generar_cff(recetas)
    if "--escribir" in sys.argv:
        CFF.write_text(cff, encoding="utf-8")
        print("CITATION.cff reescrito.")
    elif not CFF.exists() or CFF.read_text(encoding="utf-8") != cff:
        print("CITATION.cff no coincide con recetas.json. Corre: python3 herramientas/autoria.py --escribir")
        sys.exit(1)
    pendientes = [r["id"] for r in recetas if any(a.get("por_confirmar") for a in r["autores"])]
    print(f"Autoría bien en {len(recetas)} recetas." + (f" Por confirmar: {', '.join(pendientes)}" if pendientes else ""))


if __name__ == "__main__":
    main()
