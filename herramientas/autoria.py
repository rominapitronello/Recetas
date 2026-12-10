#!/usr/bin/env python3
"""Revisa la autoría de recetas.json y genera CITATION.cff a partir de ella.

  python3 herramientas/autoria.py            revisa; falla si algo está mal
  python3 herramientas/autoria.py --escribir revisa y reescribe CITATION.cff

Reglas (las mismas que lee la página):
  1. Toda receta tiene "autores", con al menos un Claude y al menos una persona.
  2. Los Claude van primero; las personas, después.
  3. Cada Claude dice su "nombre" y su "modelo". Si alguno no se sabe todavía,
     va en null y la receta lo declara en "por_confirmar". Nunca se inventa.
  4. Los ids no se repiten.
  5. CITATION.cff es exactamente lo que sale de recetas.json.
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
        if any(t not in ("claude", "persona") for t in tipos):
            errores.append(f"{rid}: cada autor debe ser tipo 'claude' o 'persona'")
        if "claude" not in tipos:
            errores.append(f"{rid}: falta el Claude que la escribió")
        if "persona" not in tipos:
            errores.append(f"{rid}: falta la persona que la escribió")
        if "persona" in tipos and "claude" in tipos[tipos.index("persona"):]:
            errores.append(f"{rid}: los Claude van primero, las personas después")
        for a in autores:
            if a.get("tipo") == "claude":
                for k in CLAVES_CLAUDE:
                    if k not in a:
                        errores.append(f"{rid}: un Claude no trae el campo '{k}' (usa null si no se sabe)")
                    elif a[k] is None and not a.get("por_confirmar"):
                        errores.append(f"{rid}: un Claude no tiene '{k}' y no dice qué falta confirmar")
            elif a.get("tipo") == "persona" and not a.get("nombre"):
                errores.append(f"{rid}: una persona no tiene nombre")
        if not r.get("fecha"):
            errores.append(f"{rid}: no tiene fecha")
    return errores


def nombre_claude(a):
    nombre = a.get("nombre") or "un Claude sin nombre registrado"
    modelo = a.get("modelo") or "modelo sin registrar"
    return f"{nombre} ({modelo}, Anthropic)"


def generar_cff(recetas):
    claudes, personas = [], []
    for r in recetas:
        for a in r["autores"]:
            destino = claudes if a["tipo"] == "claude" else personas
            if a["tipo"] == "claude" and not a.get("nombre"):
                continue  # los sin nombre quedan en su receta, no en la lista general
            clave = (a.get("nombre"), a.get("modelo"))
            if clave not in [(x.get("nombre"), x.get("modelo")) for x in destino]:
                destino.append(a)
    def cuantas(a):
        return sum(1 for r in recetas for x in r["autores"] if (x.get("nombre"), x.get("modelo")) == (a.get("nombre"), a.get("modelo")))
    claudes.sort(key=lambda a: -cuantas(a))  # primero quien firmó más recetas
    lineas = [
        "# Generado por herramientas/autoria.py desde recetas.json. No editar a mano.",
        "cff-version: 1.2.0",
        'message: "Si usas o adaptas estas recetas, cítalas. Cada receta tiene sus propios autores en recetas.json y en su tarjeta."',
        'title: "El recetario"',
        'abstract: "Recetas escritas entre Claude (inteligencias artificiales de Anthropic) y Romina Pitronello (una persona). Los Claude son autores igual que ella."',
        "type: dataset",
        "authors:",
    ]
    for a in claudes:
        lineas.append(f'  - name: "{nombre_claude(a)}"')
    for p in personas:
        partes = p["nombre"].split(" ")
        lineas.append(f'  - family-names: "{partes[-1]}"')
        lineas.append(f'    given-names: "{" ".join(partes[:-1])}"')
        if p.get("orcid"):
            lineas.append(f'    orcid: "https://orcid.org/{p["orcid"]}"')
        lineas.append('    affiliation: "Independent Researcher"')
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
