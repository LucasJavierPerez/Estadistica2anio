# AGENTS.md — Estadísticas y Exploración de Datos (2º año, ITEC)

Material de la materia Estadística. Materia hermana: Ciencia de Datos (repo `CsDeDatos2anio`).

## Antes de escribir contenido

Leer en `planificacion/`:

- `articulacion.md`: coordinación con Ciencia de Datos, dominios y el hilo de harness/IA.
- `unidades.md`: unidades y cronograma.
- `datasets.md`: puntero al repo `CuencaDatos` (datasets de la cuenca agro → tambo → planta).
- `preguntas-reflexion.md`: **patrón obligatorio** para las preguntas de cada ejercicio.

## Convenciones

- Contenido en español neutro, con voseo como en el material existente.
- Todo ejercicio lleva preguntas de reflexión según `preguntas-reflexion.md`: una por paso,
  "por qué" o "qué pasaría si", ancladas en los datos, con consecuencia verificable.
- Los ejemplos usan los datasets de `CuencaDatos`; no inventar datos nuevos sin agregarlos a su generador.
- `articulacion.md` y `preguntas-reflexion.md` son compartidos con `CsDeDatos2anio`:
  si se cambian acá, copiar el cambio allá.
- El repo es **público**. Respuestas esperadas, vueltas de tuerca y todo lo que los alumnos no deban
  ver va al repo privado `guiaDocente`, en la carpeta de la materia.
- Sitio: HTML estático (GitHub Pages). `assets/estilo.css` es compartido con `CsDeDatos2anio`:
  copiar cada cambio allá. Las unidades nuevas salen de `plantilla/unidad.html`.
  Antes de cada push, correr `python3 scripts/check_links.py`. Cada sección de unidad sigue
  teoría → paso → pregunta → resumen. Notebooks y Marimo se exportan con
  `uv run python scripts/exportar.py`.
