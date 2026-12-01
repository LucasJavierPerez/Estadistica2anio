# Estadísticas y Exploración de Datos — 2º año

Tecnicatura Superior en Ciencia de Datos e Inteligencia Artificial (ITEC, RM 213/22).
Materia anual, 160 hs cátedra.

Estado: **etapa de análisis y desarrollo de contenido.**

**Sitio:** https://lucasjavierperez.github.io/Estadistica2anio/

## Contenido

| Archivo | Qué tiene |
|---|---|
| [`planificacion/ficha-materia.md`](planificacion/ficha-materia.md) | Contenidos mínimos oficiales y unidades propuestas |
| [`planificacion/articulacion.md`](planificacion/articulacion.md) | Coordinación con Ciencia de Datos, dominios, datasets e hilo de harness/IA |
| [`planificacion/unidades.md`](planificacion/unidades.md) | Unidades sobre el cronograma (borrador) |
| [`planificacion/datasets.md`](planificacion/datasets.md) | Puntero a los datasets docentes (repo CuencaDatos) |
| [`planificacion/preguntas-reflexion.md`](planificacion/preguntas-reflexion.md) | Patrón de preguntas de reflexión para los ejercicios, con ejemplos |

Materia hermana: [CsDeDatos2anio](https://github.com/LucasJavierPerez/CsDeDatos2anio).
Estilo de referencia: [AlgebraITEC](https://lucasjavierperez.github.io/AlgebraITEC/).

## Sitio

HTML estático sin build, publicado con GitHub Pages desde `main`.

| Ruta | Qué tiene |
|---|---|
| `index.html` | Portada con todas las unidades |
| `assets/estilo.css` | Estilo compartido; copia idéntica en `CsDeDatos2anio` |
| `plantilla/unidad.html` | Plantilla de unidad (no enlazada desde el sitio) |
| `scripts/check_links.py` | Chequeo de links internos y del estilo compartido |
| `unidades/`, `notebooks/`, `notebooks-html/`, `marimo/`, `demos/` | Contenido de cada unidad, a medida que se publica |

Para publicar una unidad: copiar `plantilla/unidad.html` a `unidades/uN.html` y completarla; pasar su
tarjeta de `index.html` al formato de unidad publicada (el modelo está en un comentario dentro de
`index.html`); correr `python3 scripts/check_links.py` y hacer push. Pages republica en uno o dos minutos.

### Publicar una unidad

1. Página: copiar `plantilla/unidad.html` a `unidades/uN.html`. Cada sección: teoría → paso → pregunta → resumen.
2. Notebook en `notebooks/uN.ipynb` (sin salidas) y versión interactiva en `marimo/uN.py`.
3. `uv run python scripts/exportar.py` — ejecuta el notebook y genera `notebooks-html/` y `marimo/uN/`.
4. En `index.html`, pasar la tarjeta a publicada.
5. `python3 scripts/check_links.py` y `python3 -m unittest discover -s scripts` antes del push.
