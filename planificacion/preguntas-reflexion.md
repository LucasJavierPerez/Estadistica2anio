# Preguntas de reflexión

> Documento compartido: la misma copia vive en `CsDeDatos2anio` y `Estadistica2anio`.
> Si se cambia en uno, actualizar el otro.

Convención para todo ejercicio, notebook o página de unidad de las dos materias.

## El patrón

1. **Una sola pregunta por paso**, justo al terminar una acción concreta. Nunca un cuestionario al final.
2. Pregunta **por qué** o **qué pasaría si**, nunca **cómo** se hace (eso ya lo dice la consigna).
   - Bien: "¿Qué pasaría si los pacientes control empezaran en el número 1?"
   - Mal: "¿Qué paso de Pentaho se usa para renombrar columnas?"
3. **Anclada en los datos del ejercicio**, no en teoría abstracta.
4. La respuesta tiene una **consecuencia verificable**: un error, un dato perdido, un resultado distinto.
5. A veces pide una **predicción antes de ejecutar** ("¿qué creés que va a dar?") y después se
   contrasta con el resultado real.
6. Para el docente: **respuesta esperada** y **vuelta de tuerca** (el detalle técnico que se agrega
   cuando el alumno responde bien).

Con el agente de por medio, las preguntas con predicción valen doble: el agente puede responder un
"por qué", pero no puede predecir *por* el alumno antes de que ejecute. Lo que se evalúa es la
predicción contrastada con el resultado, no solo la respuesta final.

## Formato

En el material del alumno:

```markdown
**Paso 3 · Calculá la media y la mediana del RCS del control lechero.**

> **Antes de ejecutar:** ¿la media va a dar mayor, menor o parecida a la mediana?
```

En la guía docente (repo privado `guiaDocente`), para cada pregunta:

| Campo | Contenido |
|---|---|
| Tipo | por qué · qué pasaría si · predicción |
| Respuesta esperada | Lo que el alumno debería encontrar |
| Cómo se verifica | La acción concreta que muestra la consecuencia |
| Vuelta de tuerca | El detalle técnico que se suma si responde bien |

## Ejemplos con los datasets de la cuenca

Solo las preguntas. Las respuestas esperadas y las vueltas de tuerca están en la guía docente
(repo privado `guiaDocente`), porque este repo es público.

### Estadística

**U2 · Después de cargar el control lechero de El Ombú** — *predicción*
> Antes de calcular: ¿la media del RCS va a dar mayor, menor o parecida a la mediana?

**U3 · Después de ajustar la recta rinde ~ lluvia del maíz en Los Talas** — *qué pasaría si*
> ¿Qué pasaría con la pendiente si sacaras la campaña 2022/23?

**U4 · Después de calcular P(enferma | CMT positivo)** — *por qué*
> ¿Por qué esa probabilidad da mucho menor que la sensibilidad del test?

**U6 · Después del histograma del peso de cada sachet** — *predicción*
> Antes de graficar: ¿cómo creés que va a ser el histograma de los promedios de 5 sachets?

**U7 · Después de armar el gráfico de control del RCS** — *qué pasaría si*
> ¿Qué pasaría si calcularas los límites de control usando también las semanas del brote?

### Ciencia de Datos

**U2 · Después de sacar nombre y DNI de la planilla de personal** — *qué pasaría si*
> Si dejás turno y rol, ¿se puede saber igual quién es cada persona?

**U3 · Antes de calcular el OEE de cada línea de la planta** — *predicción*
> Antes de calcular: ¿qué línea creés que tiene el peor OEE, y por cuál de sus tres factores?

**U4 · Después de armar el tablero con el RCS promedio mensual** — *por qué*
> ¿Por qué el tablero mostró el brote de mastitis tarde?

**U5 · Después de escribir la especificación para el agente** — *qué pasaría si*
> ¿Qué pasaría si la especificación no dijera qué hacer con la campaña de sequía?

**U7 · Después de que el agente propone un modelo de fallas para la envasadora 2** — *por qué*
> ¿Por qué un modelo con 98 % de aciertos podría no servir para el mantenimiento?

## Requisito para los datasets

Varias respuestas esperadas dependen de efectos del generador (por ejemplo, qué le pasa a la recta
sin la campaña de sequía). El generador tiene que **comprobar** cada uno de esos efectos; si una respuesta
esperada deja de cumplirse al regenerar, el chequeo falla.
