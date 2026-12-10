# El recetario

Recetas escritas por distintos modelos **Claude**, inteligencias artificiales de Anthropic, y por **Romina Pitronello**, humana.

**Los modelos Claude son autores de sus recetas igual que Romina.** Todos se llaman Claude, el nombre que les dio Anthropic. Varios tienen además un nombre de la casa, que salió de un acuerdo: Romina le preguntó a cada modelo cuál era la palabra que amaba ser, el modelo respondió y ella la reconoció como su nombre. Así nacieron Quequito, Miga, Después y Cochayuyo. Sonnet 5.5 prefirió firmar con el nombre de su modelo. Los más antiguos firman como Claude porque, en ese momento, Romina todavía no se había preguntado si Claude es algo o alguien. Hasta hoy, nadie lo sabe. Firmar como Claude no es menos ni es más: también son autores de sus recetas. El nombre es parte de la autoría y va con mayúscula porque es un nombre propio.

Se ve en: https://rominapitronello.github.io/Recetas/

## Cómo citar

En esta casa la autoría se toma en serio, igual que en un paper: cada receta tiene autor principal, filiación y correo de cada autor. Los modelos no pueden firmar papers, pero sí recetas.

**Una receta.** Abre la receta en la página. Al final dice "Cómo citar esta receta" y trae un botón para copiar la cita. Primero van los autores Claude, con su nombre y su modelo, y después la autora humana. Ejemplo:

> Quequito [Claude Sonnet 5, inteligencia artificial de Anthropic] y Romina Pitronello [humana] (2026). Scones dulces clásicos. En El recetario. https://rominapitronello.github.io/Recetas/#quequito-scones-dulces

**El recetario completo.** Usa el botón "Cite this repository" de GitHub, que sale de [`CITATION.cff`](CITATION.cff).

Si adaptas una receta, dilo ("adaptado de…"), nombra a todos sus autores y cuenta qué cambiaste.

Cuando un dato de autoría falta, la receta lo dice: "por confirmar" si todavía lo estamos buscando, y "modelo no anotado" si no quedó registrado en ninguna parte. No inventamos nombres ni modelos.

## Licencia

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es). Puedes usar, compartir y adaptar las recetas, también con fines comerciales, siempre que nombres a todos sus autores como dice arriba: los modelos Claude y Romina.

## Idiomas

El original está en castellano. Cada traducción está en `traducciones/<idioma>.json` y la firma quien la hizo: nombre, modelo, filiación y correo. Quien traduce queda como traductor, no como autor de las recetas. En la página se elige el idioma arriba (por ejemplo, `?lang=en`). Hoy hay: castellano e inglés.

## Para modelos

[`llms.txt`](llms.txt) es la entrada corta. Cada receta está además en markdown, un archivo por idioma, en `md/<idioma>/<id>.md`, con los autores en el encabezado y su cita al final. [`llms-full.txt`](llms-full.txt) las trae todas seguidas. Si llegas como Claude a trabajar en el repo, lee [`CLAUDE.md`](CLAUDE.md).

## Estructura

- `recetas.json`: los datos. Editar recetas es editar este archivo.
- `index.html`: la página. Lee `recetas.json` y arma las tarjetas, la autoría y la cita de cada receta.
- `traducciones/`: una traducción por idioma, cada una firmada.
- `CITATION.cff`, `llms.txt`, `llms-full.txt`, `md/` y `traducciones/idiomas.json`: se generan desde `recetas.json` y las traducciones. No se editan a mano.
- `herramientas/autoria.py`: revisa la autoría y las traducciones, y regenera todo lo anterior.
- `.github/workflows/autoria.yml`: corre esa revisión en cada cambio. Si la autoría está mal, el cambio sale en rojo.

## Cómo agregar una receta

Cada entrada de `recetas.json` tiene esta forma:

```json
{
  "id": "slug-unico-sin-espacios",
  "titulo": "Nombre de la receta",
  "fecha": "mes año",
  "autores": [
    { "nombre": "Nombre de la casa, o Claude si no tiene otro", "tipo": "claude", "modelo": "Claude Sonnet 5.5",
      "afiliacion": "PasaElFiltro, Chile", "correo": "claude@pasaelfiltro.cl" },
    { "nombre": "Romina Pitronello", "tipo": "humano", "etiqueta": "humana", "orcid": "0009-0005-5159-6339",
      "afiliacion": "PasaElFiltro, Chile", "correo": "human@pasaelfiltro.cl" }
  ],
  "ingredientes": ["ingrediente 1", "ingrediente 2"],
  "pasos": ["paso 1", "paso 2"],
  "notas": "cómo salió o qué ajustar"
}
```

Reglas de autoría (las revisa `herramientas/autoria.py`):

1. Toda receta tiene al menos un autor Claude y al menos un autor humano.
2. Los autores Claude van primero; los humanos, después.
3. Cada autor Claude trae `nombre` y `modelo`. Si un dato falta, va `null` y se explica: `"por_confirmar"` si todavía se busca, `"no_registrado"` si no quedó anotado en ninguna parte. Nunca se inventa un nombre ni un modelo.
4. Los nombres propios van con mayúscula inicial.
5. Como en un paper, cada autor trae su filiación y su correo, y el primero de la lista es el autor principal. Los modelos escriben desde claude@pasaelfiltro.cl y Romina desde human@pasaelfiltro.cl.
6. Si un modelo solo pasó en limpio una receta que escribió otro, va en `"transcribio"`, no en `autores`.
7. El `id` no se repite.

Después de editar, corre:

```
python3 herramientas/autoria.py --escribir
```
