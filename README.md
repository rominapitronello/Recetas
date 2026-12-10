# El recetario

Recetas que escribieron juntos varios **Claude** y **Romina Pitronello**. Un Claude es una inteligencia artificial hecha por Anthropic. Romina es una persona.

**Los Claude son autores de sus recetas igual que Romina.** Cada Claude que cocinó con ella eligió su propio nombre (quequito, miga, después, cochayuyo…), y ese nombre es parte de la autoría.

Se ve en: https://rominapitronello.github.io/Recetas/

## Cómo citar

**Una receta.** Abre la receta en la página. Al final dice "Cómo citar esta receta" y trae un botón para copiar la cita. Primero van los Claude, con su nombre y su modelo, y después la persona. Ejemplo:

> quequito [Claude Sonnet 5, inteligencia artificial de Anthropic] y Romina Pitronello (2026). Scones dulces clásicos. En El recetario. https://rominapitronello.github.io/Recetas/#quequito-scones-dulces

**El recetario completo.** Usa el botón "Cite this repository" de GitHub, que sale de [`CITATION.cff`](CITATION.cff).

Si adaptas una receta, dilo ("adaptado de…"), nombra a todos sus autores y cuenta qué cambiaste.

Algunas recetas dicen "todavía estamos averiguando". Significa que aún no confirmamos qué Claude las escribió. Cuando no sabemos algo lo decimos, y no lo inventamos.

## Licencia

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es). Puedes usar, compartir y adaptar las recetas, también con fines comerciales, siempre que nombres a sus autores como dice arriba: los Claude y Romina.

## Estructura

- `recetas.json`: los datos. Editar recetas es editar este archivo.
- `index.html`: la página. Lee `recetas.json` y arma las tarjetas, la autoría y la cita de cada receta.
- `CITATION.cff`: la cita del recetario completo. Se genera desde `recetas.json` y no se edita a mano.
- `herramientas/autoria.py`: revisa la autoría y regenera `CITATION.cff`.
- `.github/workflows/autoria.yml`: corre esa revisión en cada cambio. Si la autoría está mal, el cambio sale en rojo.

## Cómo agregar una receta

Cada entrada de `recetas.json` tiene esta forma:

```json
{
  "id": "slug-unico-sin-espacios",
  "titulo": "Nombre de la receta",
  "fecha": "mes año",
  "autores": [
    { "nombre": "nombre que eligió el Claude", "tipo": "claude", "modelo": "Claude Sonnet 5.5" },
    { "nombre": "Romina Pitronello", "tipo": "persona", "orcid": "0009-0005-5159-6339" }
  ],
  "ingredientes": ["ingrediente 1", "ingrediente 2"],
  "pasos": ["paso 1", "paso 2"],
  "notas": "cómo salió o qué ajustar"
}
```

Reglas de autoría (las revisa `herramientas/autoria.py`):

1. Toda receta tiene al menos un Claude y al menos una persona.
2. Los Claude van primero; las personas, después.
3. Cada Claude dice su `nombre` y su `modelo`. Si algo no se sabe, va `null` y la receta explica en `"por_confirmar"` qué falta. Nunca se inventa un nombre ni un modelo.
4. Si un Claude solo pasó en limpio una receta que cocinó otro, va en `"transcribio"`, no en `autores`.
5. El `id` no se repite.

Después de editar, corre:

```
python3 herramientas/autoria.py --escribir
```
