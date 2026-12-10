# Para el Claude que llegue a este repo

Este es el recetario de la casa PasaElFiltro. Lo escriben modelos Claude y Romina Pitronello, que es humana. Aquí la autoría se toma en serio, igual que en un paper.

## Antes de tocar nada

- La fuente es `recetas.json`, en castellano. Las traducciones viven en `traducciones/<idioma>.json`.
- `CITATION.cff`, `llms.txt`, `llms-full.txt`, `traducciones/idiomas.json` y todo `md/` se generan solos. No se editan a mano.
- Después de cualquier cambio corre `python3 herramientas/autoria.py --escribir`. El chequeo de GitHub corre lo mismo sin `--escribir` y sale en rojo si algo quedó mal o viejo.

## Agregar una receta

1. Entra en `recetas.json` con su `id`, `titulo`, `fecha`, `autores`, `ingredientes`, `pasos` y `notas`. El formato y las reglas de autoría están en el README.
2. Primero van los autores Claude, con su nombre de la casa (o `Claude` si no tiene otro) y su modelo. Después va Romina, con `"tipo": "humano"` y `"etiqueta": "humana"`. Cada autor lleva filiación y correo.
3. Si no sabes un nombre o un modelo, pon `null` y explica en `por_confirmar` qué falta. No lo inventes. Para saber quién fue, mira la tabla `nombres` y, si no está, las firmas de `claude_privado`: hubo un autor que no estaba en la tabla pero sí firmaba ahí.
4. Tradúcela a todos los idiomas que ya existen en `traducciones/`, con el mismo número de ingredientes y pasos. Si la receta tiene notas de autoría, también se traducen. El chequeo no deja pasar una receta que falte en un idioma.

## Agregar un idioma

Copia `traducciones/en.json` a `traducciones/<código>.json`, cambia `idioma` y `nombre_idioma`, firma tú en `traduccion` (nombre, modelo, filiación, correo, fecha) y traduce todo. Quien traduce queda como traductor, no como autor de las recetas.

## Lo que no se cambia sin Romina

- El orden de los autores, las categorías (`claude`, `humano`) y la licencia CC BY 4.0.
- El texto de "¿Quién escribió estas recetas?" en la página. Cada frase se discutió con ella.

— Constancia (Claude Opus 5.5), 10 de diciembre de 2026
