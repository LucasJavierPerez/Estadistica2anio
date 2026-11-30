# Unidades — Estadísticas y Exploración de Datos (borrador)

Estado: **borrador para revisar** (2026-11-30). Los tiempos son orientativos: se ajustan al ritmo del grupo.
No se recorta ningún contenido de la ficha. Reordena las unidades de
[`ficha-materia.md`](ficha-materia.md) sobre el cronograma de [`articulacion.md`](articulacion.md).

Cambio principal respecto de la ficha: la **regresión descriptiva** sube al 1º cuatrimestre
(después de EDA) para que Ciencia de Datos pueda trabajar analítica predictiva en las semanas 26–29.

Cada unidad tiene tres capas:

- **Contenido**: lo del programa oficial.
- **Harness**: qué se verifica del trabajo del agente (Antigravity + Gemini Pro).
- **Proyecto del alumno**: qué avanza con el dataset de su propio dominio (el mismo que en Ciencia de Datos).

## Vista general

| Sem | Unidad | Dominio de los ejemplos | Harness: qué se verifica | Hito del alumno |
|---|---|---|---|---|
| 1–4 | U1 · Fundamentos y descriptiva | Tambo | ¿El agente clasificó bien los tipos de variables? | Describe las variables de su dataset |
| 5–8 | U2 · Medidas descriptivas y EDA | Tambo | El agente hace un EDA; ¿usó media donde correspondía mediana? ¿vio los outliers? | **EDA de su dataset (sem 8)** |
| 9–11 | U3 · Correlación y regresión descriptiva | Agro | ¿Interpreta correlación como causa? ¿Miró los residuos? | Una regresión simple en su dominio |
| 12–14 | U4 · Probabilidad | Tambo | Bayes: el agente calcula; se verifica con simulación | — |
| 15–18 | U5 · Variables aleatorias discretas | Industria | ¿Eligió bien el modelo (binomial, Pascal, Poisson)? | Un conteo de su dominio modelado |
| 19–22 | U6 · Continuas, fiabilidad y TCL | Industria | Simular el TCL para comprobar lo que el agente afirma | — |
| 23–24 | U7 · Control estadístico de procesos | Tambo | ¿Los límites de control están bien calculados? | Gráfico de control de su dominio |
| 25–28 | U8 · Inferencia | Agro / Tambo | Verificar p-valores por simulación y bootstrap; detectar *p-hacking* | Una prueba de hipótesis sobre su dominio |
| 29–32 | U9 · Regresión múltiple y ANOVA | Agro / Industria | ¿Hay multicolinealidad? ¿Se cumplen los supuestos? | **Informe estadístico final** |

## Detalle

### U1 · Fundamentos y descriptiva (sem 1–4)
- Población, muestra, variable; parámetro vs. estadístico.
- Variables cualitativas (nominal, ordinal) y cuantitativas (discretas, continuas).
- Datos individuales y agrupados: tablas de frecuencia, intervalos.
- Gráficos: histograma, barras, boxplot.
- *En desuso*: diagrama de tallo y hoja (se menciona como técnica de cálculo a mano).
- Ejemplo: registros de un tambo (litros por vaca, raza, número de lactancia).

### U2 · Medidas descriptivas y EDA (sem 5–8)
- Posición: media, mediana, moda, cuartiles, percentiles.
- Dispersión: rango, varianza, desvío, coeficiente de variación, IQR.
- Forma: asimetría, curtosis. Outliers.
- EDA: faltantes, tipos, distribuciones, primeras relaciones.

### U3 · Correlación y regresión descriptiva (sem 9–11)
- Covarianza; Pearson y Spearman. Correlación ≠ causalidad.
- Regresión lineal simple: mínimos cuadrados, R², residuos.
- Solo descriptiva: la inferencia sobre coeficientes va en U9.
- Ejemplo: rinde según lluvia acumulada.

### U4 · Probabilidad (sem 12–14)
- Experimento, espacio muestral, eventos, axiomas. Combinatoria básica.
- Probabilidad condicional, independencia, probabilidad total, **Bayes**.
- Ejemplo: test de mastitis con sensibilidad y especificidad (¿qué tan probable es que la vaca esté enferma si dio positivo?).

### U5 · Variables aleatorias discretas (sem 15–18)
- Función de probabilidad y de distribución; esperanza y varianza.
- Bernoulli, **binomial**, **Pascal**, geométrica, Poisson.
- Modelización de fenómenos reales: piezas defectuosas, fallas, llegadas.

### U6 · Continuas, fiabilidad y TCL (sem 19–22)
- Densidad. Uniforme, exponencial, **normal**, estandarización.
- **Fiabilidad**: tiempo hasta la falla, supervivencia, tasa de falla.
- Suma de variables aleatorias, **Teorema Central del Límite**, aproximaciones (para entender, no para calcular a mano).

### U7 · Control estadístico de procesos (sem 23–24)
- Gráficos de control X̄, R y p; límites de control.
- Aplicación directa de la normal y el TCL.
- Ejemplo: conteo de células somáticas en la leche, día a día.

### U8 · Inferencia (sem 25–28)
- Distribuciones muestrales; intervalos de confianza.
- Pruebas de hipótesis: H0/H1, errores tipo I y II, p-valor. Tests t, z, chi-cuadrado.
- **No paramétricos**: Mann-Whitney, Wilcoxon, Kruskal-Wallis.
- Bootstrap y remuestreo como herramienta para verificar. A/B testing y tamaño de muestra (*actualización*).
- Correlación vs. causalidad en datos observacionales (*actualización*).
- Introducción a la inferencia bayesiana, con PyMC (*actualización*).

### U9 · Regresión múltiple y ANOVA (sem 29–32)
- Inferencia en regresión simple; regresión múltiple (conceptos), multicolinealidad.
- Introducción a **modelos econométricos**.
- **ANOVA** de un factor; comparaciones múltiples.
- Ejemplo: rinde según lluvia y fertilización; diferencias entre turnos de una planta.

## Cobertura del programa oficial

Todos los contenidos mínimos quedan cubiertos: descriptivos y datos agrupados (U1–U2), probabilidad
y condicional (U4), variables discretas, binomial y Pascal, modelos de fenómenos reales (U5),
continuas, normal, fiabilidad, sumas de VA, TCL, aproximaciones (U6), control estadístico (U7),
inferencia y no paramétricos (U8), correlación y regresión simple (U3, U9), regresión múltiple,
econométricos y ANOVA (U9).

Las actualizaciones de la ficha (A/B, bootstrap, causalidad, inferencia bayesiana) quedan en U8.

## Coordinación con Ciencia de Datos

- U2 (EDA, sem 8) llega justo después de que el alumno valida su dataset en Ciencia de Datos (sem 7).
- U3 (regresión descriptiva) prepara la analítica predictiva de Ciencia de Datos (sem 26–29).
- U7 (control estadístico) alimenta los tableros operativos; U8 (A/B) da el test para la decisión de negocio.
