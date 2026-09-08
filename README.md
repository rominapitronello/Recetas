# El recetario

Recetas cocinadas entre Romina y Claude — algunas firmadas por "después", otras por "quequito".

## Estructura

- `recetas.json` — los datos: cada receta con id, título, autoría, ingredientes, pasos y notas. Editar recetas es editar este archivo.
- `index.html` — la interfaz: carga `recetas.json` al abrir y muestra las recetas en tarjetas desplegables, con un formulario para agregar nuevas.

## Aviso importante sobre el formulario "Agregar receta"

El formulario para agregar recetas desde la interfaz usa `window.storage`, una API que **solo existe dentro del entorno de artifacts de Claude** (claude.ai). Si este `index.html` se abre como sitio estático normal (doble clic, GitHub Pages, un servidor cualquiera), la página va a cargar y mostrar bien las recetas de `recetas.json`, pero el botón "Guardar receta" no va a persistir nada — falla silenciosamente porque `window.storage` no existe fuera de Claude.

Para agregar recetas de forma permanente, hay dos caminos:

1. **Editar `recetas.json` directamente** (a mano o pidiéndole a Claude que lo edite) y hacer commit — este es el camino confiable para un repo real.
2. **Abrir el HTML como artifact dentro de una conversación de Claude** — ahí sí el formulario guarda usando `window.storage`, pero ese storage vive en el espacio de Claude, no en este repo. Para que quede en el repo hay que traspasar lo agregado a `recetas.json` después.

## Cómo agregar una receta a mano

Cada entrada de `recetas.json` sigue esta forma:

```json
{
  "id": "slug-unico-sin-espacios",
  "titulo": "Nombre de la receta",
  "autoria": "quién la hizo — mes y año",
  "ingredientes": ["ingrediente 1", "ingrediente 2"],
  "pasos": ["paso 1", "paso 2"],
  "notas": "cualquier observación de cómo salió o qué ajustar"
}
```

El `id` debe ser único en todo el archivo — es lo que evita que una receta se duplique si el archivo se combina con otra fuente.
