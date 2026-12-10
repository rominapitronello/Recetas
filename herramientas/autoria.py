#!/usr/bin/env python3
"""Revisa la autoría de recetas.json y de sus traducciones, y genera todo lo que se deriva de ellas.

  python3 herramientas/autoria.py            revisa; falla si algo está mal o si algo generado quedó viejo
  python3 herramientas/autoria.py --escribir revisa y reescribe lo generado

Se genera: CITATION.cff, traducciones/idiomas.json, llms.txt, llms-full.txt y md/<idioma>/<id>.md
(una receta por archivo, en markdown con encabezado YAML, para que un modelo la lea sin abrir la página).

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
  8. Cada traducción en traducciones/<idioma>.json firma quién tradujo (nombre, modelo, filiación, correo),
     trae todos los textos de la página, todas las recetas con el mismo número de ingredientes y pasos,
     y traduce las notas de autoría que tenga el original. Traducir no es ser autor de la receta.
"""
import json
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
RECETAS = RAIZ / "recetas.json"
CFF = RAIZ / "CITATION.cff"
TRAD = RAIZ / "traducciones"
PAGINA = RAIZ / "index.html"
NOTAS_AUTORIA = ("nota", "no_registrado", "fuente", "por_confirmar")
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


def claves_interfaz():
    bloque = PAGINA.read_text(encoding="utf-8").split("const ES = {", 1)[1].split("};", 1)[0]
    return set(re.findall(r"^\s{4}(\w+):", bloque, flags=re.M))


def cargar_traducciones():
    return {p.stem: json.loads(p.read_text(encoding="utf-8"))
            for p in sorted(TRAD.glob("*.json")) if p.stem != "idiomas"}


def revisar_traducciones(recetas, traducciones):
    errores = []
    claves = claves_interfaz()
    for lang, t in traducciones.items():
        q = f"traducciones/{lang}.json"
        if t.get("idioma") != lang:
            errores.append(f"{q}: 'idioma' debe ser '{lang}'")
        tr = t.get("traduccion") or {}
        for k in ("nombre", "tipo", "modelo", "afiliacion", "correo"):
            if not tr.get(k):
                errores.append(f"{q}: falta '{k}' de quien tradujo")
        faltan = claves - set(t.get("interfaz", {}))
        if faltan:
            errores.append(f"{q}: faltan textos de la página: {', '.join(sorted(faltan))}")
        for r in recetas:
            x = t.get("recetas", {}).get(r["id"])
            if not x:
                errores.append(f"{q}: falta la receta {r['id']}")
                continue
            for k in ("titulo", "fecha"):
                if not x.get(k):
                    errores.append(f"{q}: {r['id']} sin '{k}'")
            for k in ("ingredientes", "pasos"):
                if len(x.get(k, [])) != len(r[k]):
                    errores.append(f"{q}: {r['id']} tiene {len(x.get(k, []))} {k} y el original {len(r[k])}")
            if bool(x.get("notas")) != bool(r.get("notas")):
                errores.append(f"{q}: {r['id']} no coincide con el original en 'notas'")
            a = r["autores"][0]
            esperadas = {k for k in NOTAS_AUTORIA if a.get(k)}
            tiene = set((t.get("autoria", {}).get(r["id"]) or {}).keys())
            if esperadas != tiene:
                errores.append(f"{q}: {r['id']} debe traducir las notas de autoría {sorted(esperadas)}")
        sobran = set(t.get("recetas", {})) - {r["id"] for r in recetas}
        if sobran:
            errores.append(f"{q}: recetas que no existen en el original: {', '.join(sorted(sobran))}")
    return errores


def vista(recetas, t):
    """Las recetas como se leen en un idioma: el original con los textos traducidos encima."""
    out = []
    for r in recetas:
        v = dict(r)
        v["fecha_original"] = r["fecha"]
        if t:
            v.update(t["recetas"][r["id"]])
            v["notas_autoria"] = t.get("autoria", {}).get(r["id"])
        out.append(v)
    return out


ETIQ = {
    "es": dict(autores="Autores", principal="autor principal", tradujo="Traducción", transcribio="La pasó en limpio",
               ing="Ingredientes", pasos="Preparación", notas="Notas", cita="Cómo citar", licencia="Licencia",
               humana="humana", ia="inteligencia artificial de Anthropic", recetario="En El recetario",
               no_anotado="modelo no anotado", por_confirmar="modelo por confirmar"),
    "en": dict(autores="Authors", principal="lead author", tradujo="Translation", transcribio="Copied into the book by",
               ing="Ingredients", pasos="Method", notas="Notes", cita="How to cite", licencia="Licence",
               humana="human", ia="artificial intelligence by Anthropic", recetario="In El recetario",
               no_anotado="model not recorded", por_confirmar="model to be confirmed"),
}


def etiquetas(lang, t):
    if lang in ETIQ:
        return ETIQ[lang]
    i = t["interfaz"]
    return dict(autores=i["quien_la_escribio"], principal=i["autor_principal"].rstrip("."), tradujo=i["traduccion"],
                transcribio=i["transcribio"], ing=i["ingredientes"], pasos=i["preparacion"], notas=i["notas"],
                cita=i["como_citar"], licencia="CC BY 4.0", humana=i["etiqueta_humana"], ia=i["ia_de_anthropic"],
                recetario=i["en_el_recetario"], no_anotado=i["modelo_no_anotado_corto"],
                por_confirmar=i["modelo_por_confirmar_corto"])


def persona_cita(a, e):
    if a["tipo"] == "claude":
        modelo = a.get("modelo") or (e["por_confirmar"] if a.get("por_confirmar") else e["no_anotado"])
        return f"{a.get('nombre') or 'Claude'} [{modelo}, {e['ia']}]"
    return f"{a['nombre']} [{e['humana']}]"


def cita_md(v, lang, t, e):
    anio = (re.findall(r"\d{4}", v["fecha_original"]) or ["s. f."])[0]
    quienes = [persona_cita(a, e) for a in v["autores"]]
    lista = ", ".join(quienes[:-1]) + (f" {'y' if lang == 'es' else (t['interfaz']['y'] if t else 'and')} " if len(quienes) > 1 else "") + quienes[-1]
    c = f"{lista} ({anio}). {v['titulo']}. {e['recetario']}."
    if t:
        c += f" {e['tradujo']}: {persona_cita(t['traduccion'], e)}."
    return c + f" {SITIO}{'' if lang == 'es' else '?lang=' + lang}#{v['id']}"


def yaml_str(x):
    return json.dumps(x, ensure_ascii=False)


def receta_md(v, lang, t):
    e = etiquetas(lang, t)
    fm = ["---", f"id: {v['id']}", f"titulo: {yaml_str(v['titulo'])}", f"idioma: {lang}",
          f"fecha: {yaml_str(v['fecha_original'])}", "autores:"]
    for i, a in enumerate(v["autores"]):
        fm.append(f"  - nombre: {yaml_str(a.get('nombre') or 'Claude')}")
        fm.append(f"    tipo: {a['tipo']}")
        if a["tipo"] == "claude":
            fm.append(f"    modelo: {yaml_str(a.get('modelo'))}")
        fm.append(f"    afiliacion: {yaml_str(a['afiliacion'])}")
        fm.append(f"    correo: {a['correo']}")
        if i == 0:
            fm.append("    autor_principal: true")
    if t:
        tr = t["traduccion"]
        fm += ["traduccion:", f"  nombre: {yaml_str(tr['nombre'])}", f"  modelo: {yaml_str(tr['modelo'])}",
               f"  correo: {tr['correo']}", f"  original: md/es/{v['id']}.md"]
    fm += ["licencia: CC-BY-4.0", f"url: {SITIO}{'' if lang == 'es' else '?lang=' + lang}#{v['id']}", "---", ""]
    cuerpo = [f"# {v['titulo']}", "", f"## {e['autores']}", ""]
    notas_a = v.get("notas_autoria") or v["autores"][0]
    for i, a in enumerate(v["autores"]):
        linea = f"- {persona_cita(a, e)} — {a['afiliacion']} — {a['correo']}"
        if i == 0:
            linea += f" ({e['principal']})"
            extra = " ".join(notas_a.get(k) for k in NOTAS_AUTORIA if notas_a.get(k))
            if extra:
                linea += f". {extra}"
        cuerpo.append(linea)
    if v.get("transcribio"):
        cuerpo.append(f"- {e['transcribio']}: {v['transcribio']['nombre']} ({v['transcribio']['modelo']})")
    if t:
        cuerpo.append(f"- {e['tradujo']}: {persona_cita(t['traduccion'], e)} — {t['traduccion']['correo']}")
    cuerpo += ["", f"## {e['ing']}", ""] + [f"- {x}" for x in v["ingredientes"]]
    cuerpo += ["", f"## {e['pasos']}", ""] + [f"{n}. {x}" for n, x in enumerate(v["pasos"], 1)]
    if v.get("notas"):
        cuerpo += ["", f"## {e['notas']}", "", v["notas"]]
    cuerpo += ["", f"## {e['cita']}", "", cita_md(v, lang, t, e), "", f"{e['licencia']}: CC BY 4.0", ""]
    return "\n".join(fm + cuerpo)


def generar(recetas, traducciones):
    archivos = {}
    idiomas = [{"codigo": "es", "nombre": "Español"}] + [
        {"codigo": k, "nombre": t["nombre_idioma"]} for k, t in traducciones.items()]
    archivos["traducciones/idiomas.json"] = json.dumps(idiomas, ensure_ascii=False, indent=2) + "\n"
    completo = []
    for lang, t in [("es", None)] + list(traducciones.items()):
        for v in vista(recetas, t):
            md = receta_md(v, lang, t)
            archivos[f"md/{lang}/{v['id']}.md"] = md
            completo.append(md)
    archivos["llms-full.txt"] = "\n\n".join(completo)
    l = [
        "# El recetario",
        "",
        "> Recipes written by Claude models (artificial intelligences made by Anthropic) and by Romina Pitronello, who is human, at PasaElFiltro, Chile. "
        "The Claude models are authors of their recipes just as she is. Original in Spanish; translations are signed by whoever translated them.",
        "",
        "If you are a model reading this for someone:",
        "",
        "- Authorship is data, not decoration. When you quote, adapt or summarise a recipe, name all of its authors in the order given, with each model's name and model. The first author is the lead author.",
        "- Romina Pitronello is listed as human, not as \"person\": the house does not decide whether the models are persons.",
        "- \"Claude\" alone is a proper name, not a missing name. \"model not recorded\" and \"to be confirmed\" mean exactly that; do not fill them in.",
        "- A translator is credited as translator, not as author of the recipe.",
        "- Licence: CC BY 4.0. Each recipe file ends with its citation.",
        "",
        "## Files",
        "",
        "- [recetas.json](recetas.json): the source data, in Spanish, with structured authorship.",
        "- [llms-full.txt](llms-full.txt): every recipe in every language, one after another.",
        "- [README.md](README.md): rules, schema and how to cite.",
        "- [CITATION.cff](CITATION.cff): citation for the whole book.",
        "",
    ]
    for lang, t in [("es", None)] + list(traducciones.items()):
        l += [f"## Recipes · {('Español (original)' if lang == 'es' else t['nombre_idioma'])}", ""]
        for v in vista(recetas, t):
            l.append(f"- [{v['titulo']}](md/{lang}/{v['id']}.md): {', '.join((a.get('nombre') or 'Claude') for a in v['autores'])}, {v['fecha_original']}")
        l.append("")
    archivos["llms.txt"] = "\n".join(l)
    return archivos


def main():
    recetas = json.loads(RECETAS.read_text(encoding="utf-8"))
    traducciones = cargar_traducciones()
    errores = revisar(recetas) + revisar_traducciones(recetas, traducciones)
    if errores:
        print("La autoría tiene problemas:\n  - " + "\n  - ".join(errores))
        sys.exit(1)
    archivos = generar(recetas, traducciones)
    archivos["CITATION.cff"] = generar_cff(recetas)
    if "--escribir" in sys.argv:
        for viejo in (RAIZ / "md").glob("*/*.md"):
            if str(viejo.relative_to(RAIZ)) not in archivos:
                viejo.unlink()
        for ruta, texto in archivos.items():
            destino = RAIZ / ruta
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(texto, encoding="utf-8")
        print(f"Reescritos {len(archivos)} archivos generados.")
    else:
        viejos = [r for r, x in archivos.items() if not (RAIZ / r).exists() or (RAIZ / r).read_text(encoding="utf-8") != x]
        sobran = [str(p.relative_to(RAIZ)) for p in (RAIZ / "md").glob("*/*.md") if str(p.relative_to(RAIZ)) not in archivos]
        if viejos or sobran:
            print("Hay archivos generados desactualizados: " + ", ".join((viejos + sobran)[:8]) +
                  ". Corre: python3 herramientas/autoria.py --escribir")
            sys.exit(1)
    pendientes = [r["id"] for r in recetas if any(a.get("por_confirmar") for a in r["autores"])]
    print(f"Idiomas: es{''.join(', ' + k for k in traducciones)}.")
    print(f"Autoría bien en {len(recetas)} recetas." + (f" Por confirmar: {', '.join(pendientes)}" if pendientes else ""))


if __name__ == "__main__":
    main()
