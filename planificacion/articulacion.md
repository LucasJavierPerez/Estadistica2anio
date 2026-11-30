# Articulación Ciencia de Datos ↔ Estadísticas y Exploración de Datos

> Documento compartido: la misma copia vive en los repos `CsDeDatos2anio` y `Estadistica2anio`.
> Si se cambia en uno, actualizar el otro.

Estado: **borrador — etapa de análisis** (2026-11-30).

## Idea central

Las dos materias son anuales (160 hs cátedra, 5 por semana, 32 semanas) y se cursan en paralelo.
El **conocimiento del dominio** es un contenido más: se aprende a entrar a un negocio que no se conoce.

### Dominios

- **Material docente**: rota entre dominios de la zona (**tambo, agro, industria**). Cada tema usa el
  dominio que mejor lo muestra (ej. fiabilidad → industria, control estadístico → tambo,
  regresión → agro). Se cambia de dominio al cerrar un tema.
- **Alumnos**: cada uno elige **su propio dominio** (puede no ser ninguno de los tres) y lo lleva
  todo el año, en las dos materias. Es su proyecto: mismo dominio, mismos datos, mismo harness.

| Dominio | Estadística | Ciencia de Datos |
|---|---|---|
| Tambo | Litros/vaca, conteo de células somáticas, control estadístico de calidad de leche | KPIs del tambo, detección temprana de mastitis, sensores/collares |
| Agro | Rindes, clima, regresión rinde ~ lluvia + fertilización | Agricultura de precisión, predicción de cosecha, tablero por lote |
| Industria | Fiabilidad, gráficos de control, ANOVA entre turnos/máquinas | Mantenimiento predictivo, OEE, tablero de planta |

### Datasets docentes

Por dominio, dos tipos (decidido 2026-11-30):

- **Sintético con historia**: generado con efectos controlados (brote de mastitis, máquina que se
  degrada, sequía) para que cada tema tenga algo claro que descubrir. Mismo criterio que el dataset
  de precios de casas en Álgebra.
- **Real y público**: para contrastar con datos sucios y efectos menos nítidos.

| | Estadística | Ciencia de Datos |
|---|---|---|
| Pregunta que responde | ¿Cuánto? ¿Es real o es ruido? | ¿Para qué? ¿Qué decidimos? |
| Rol frente al agente de IA | Verificar lo que produce | Dirigirlo: contexto, especificación, límites |

## Hilo transversal: harness e IA

Cada alumno tiene Gemini Pro con Antigravity: el harness se **construye y se usa**, no solo se analiza.
El alumno dirige y verifica; el agente es el analista junior.

| Contenido oficial | Parte del harness |
|---|---|
| Relevamiento con el cliente (CdD) | Contexto del agente: negocio, glosario del dominio, diccionario de datos |
| Alcance y acuerdos (CdD) | Especificación de la tarea |
| KPIs y criterios de éxito (CdD) | Evaluaciones: cómo saber si el agente lo hizo bien |
| Ley 25.326, privacidad (CdD) | Límites: qué datos no puede tocar ni subir |
| Tableros (CdD) | Entregable del agente, revisado por el alumno |
| Simulación, inferencia (Est) | Verificación: chequear p-valores, detectar *p-hacking* del agente |

## Cronograma paralelo (propuesta)

| Semanas | Estadística | Ciencia de Datos |
|---|---|---|
| 1–8 | Descriptiva, EDA | Organizaciones, dominio, Ley 25.326 (límites antes de darle datos al agente) |
| 9–16 | **Regresión descriptiva**, probabilidad, inicio de discretas | BI descriptivo, KPIs, primer tablero sin código (Looker Studio / Sheets) |
| 17–24 | Discretas, continuas, fiabilidad, TCL, control estadístico | CRISP-DM, alcance y especificación para el agente, evaluaciones |
| 25–32 | Inferencia, A/B, regresión múltiple, ANOVA | Impacto, análisis predictivo (con regresión ya vista), regulación de IA, proyecto final |

Detalle por materia: `planificacion/unidades.md` de cada repo.

## Superposiciones resueltas

- **EDA**: lo enseña Estadística (U2). Ciencia de Datos lo usa.
- **Visualización**: la técnica la da Procesamiento de Datos (U6–7, 1º cuatrimestre). Ciencia de Datos trabaja diseño de KPIs y decisión.
- **Análisis predictivo**: Estadística ve regresión **descriptiva** (mínimos cuadrados, R²) en el
  1º cuatrimestre, después de EDA; la inferencia sobre coeficientes queda para el 2º (decidido
  2026-11-30). Así Ciencia de Datos llega a predicción (sem 26–29) con la recta ajustada ya vista.
- **A/B testing**: Estadística da el test y el tamaño de muestra; Ciencia de Datos, la decisión de negocio.
- **Control estadístico**: Estadística da los gráficos de control; Ciencia de Datos los usa en tableros operativos.

## Pendiente

- [ ] Diseñar la historia de cada dataset sintético y buscar el dataset real de cada dominio.
- [ ] Criterios mínimos del dataset del alumno (tamaño, tipos de variables, licencia) y fecha de validación temprana.
- [ ] Definir unidades finales de cada materia sobre este cronograma.
- [ ] Ver articulación con Práctica Profesionalizante I (2º cuatrimestre, 128 hs).
