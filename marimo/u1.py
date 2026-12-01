import marimo

__generated_with = "0.23.8"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt

    return mo, np, pd, plt


@app.cell
def _(mo):
    mo.md(r"""
    # Unidad 1 · Fundamentos y descriptiva

    Versión interactiva con los registros del tambo El Ombú. Movés los controles y los gráficos cambian. La teoría completa y los pasos están en la página de la unidad.
    """)
    return


@app.cell
def _(pd):
    import gzip
    import io
    from urllib.request import urlopen

    BASE = "https://lucasjavierperez.github.io/CuencaDatos/datos/limpio/tambo/"

    def leer_csv(url, **kw):
        data = urlopen(url).read()
        if data[:2] == b"\x1f\x8b":
            data = gzip.decompress(data)
        return pd.read_csv(io.BytesIO(data), **kw)

    vacas = leer_csv(BASE + "vacas.csv")
    control = leer_csv(BASE + "control_lechero.csv", parse_dates=["fecha"])
    return control, vacas


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Población y muestra

    - **Población** (tamaño $N$): todas las unidades sobre las que queremos concluir. **Muestra** (tamaño $n$): las que observamos.
    - **Parámetro** (por ejemplo $\mu$): describe a la población y es un valor fijo. **Estadístico** (por ejemplo $\bar{x}$): se calcula en la muestra y cambia de una muestra a otra.

    Acá la población son las vacas en ordeñe el 2022-07-10.
    """)
    return


@app.cell
def _(mo):
    mo.callout(mo.md("**Pensalo:** ¿Por qué el control de un mes no tiene las 260 vacas?"), kind="info")
    return


@app.cell
def _(mo):
    n_slider = mo.ui.slider(5, 200, value=30, label="Tamaño de muestra n")
    n_slider
    return (n_slider,)


@app.cell
def _(control, mo, n_slider, np, plt):
    dia = control[control.fecha == "2022-07-10"]
    litros = dia.litros_dia.to_numpy()
    mu = litros.mean()
    n = min(n_slider.value, len(litros))
    rng = np.random.default_rng(0)
    medias = np.array([rng.choice(litros, size=n, replace=False).mean() for _ in range(200)])

    fig1, ax1 = plt.subplots(figsize=(8, 3.5))
    ax1.hist(medias, bins=20, edgecolor="white")
    ax1.axvline(mu, color="crimson", linewidth=2, label="μ")
    ax1.set_xlim(litros.min(), litros.max())
    ax1.set_xlabel("x̄ de cada muestra (L)")
    ax1.set_ylabel("cantidad de muestras")
    ax1.set_title(f"200 muestras de tamaño n = {n}")
    ax1.legend()
    fig1.tight_layout()
    mo.vstack([
        fig1,
        mo.md(f"μ = {mu:.2f} · x̄ de una muestra = {medias[0]:.2f}"),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. Datos agrupados

    Una variable continua se reparte en $k$ intervalos de amplitud $c = \dfrac{\text{máx} - \text{mín}}{k}$. La regla de Sturges, $k \approx 1 + \log_2 n$, es solo un punto de partida.
    """)
    return


@app.cell
def _(mo):
    mo.callout(mo.md("**Pensalo:** ¿Qué pasaría con la forma si usaras 4 intervalos en vez de 15?"), kind="info")
    return


@app.cell
def _(mo):
    k_slider = mo.ui.slider(3, 60, value=15, label="Intervalos k")
    k_slider
    return (k_slider,)


@app.cell
def _(control, k_slider, mo, plt):
    k = k_slider.value
    amplitud = (control.litros_dia.max() - control.litros_dia.min()) / k
    fig2, ax2 = plt.subplots(figsize=(8, 3.5))
    ax2.hist(control.litros_dia, bins=k, edgecolor="white")
    ax2.set_xlabel("litros_dia (L)")
    ax2.set_ylabel("frecuencia")
    ax2.set_title(f"litros_dia con k = {k} intervalos")
    fig2.tight_layout()
    mo.vstack([fig2, mo.md(f"k = {k} · amplitud c = {amplitud:.2f} L")])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Gráficos

    Una variable cuantitativa se mira con un **histograma** (la forma) y con un **boxplot** por grupo (mediana, caja con el 50 % central, bigotes y puntos aislados). Elegí la variable.
    """)
    return


@app.cell
def _(mo):
    mo.callout(mo.md("**Antes de ejecutar:** ¿el histograma del RCS va a ser simétrico?"), kind="info")
    return


@app.cell
def _(mo):
    mo.callout(mo.md("**Antes de ejecutar:** ¿qué raza creés que da más litros por día?"), kind="info")
    return


@app.cell
def _(mo):
    variable = mo.ui.dropdown(
        ["litros_dia", "grasa_pct", "proteina_pct", "rcs_miles_ml"],
        value=None,
        label="Variable (elegí una para graficar)",
    )
    variable
    return (variable,)


@app.cell
def _(control, mo, plt, vacas, variable):
    mo.stop(variable.value is None, mo.md("Elegí una variable para ver los gráficos."))
    col = variable.value
    datos = control.merge(vacas[["vaca_id", "raza"]])
    fig3, (axh, axb) = plt.subplots(1, 2, figsize=(11, 4))
    axh.hist(datos[col].dropna(), bins=30, edgecolor="white")
    axh.set_title(f"Histograma de {col}")
    axh.set_xlabel(col)
    axh.set_ylabel("frecuencia")
    razas = sorted(datos.raza.unique())
    axb.boxplot([datos.loc[datos.raza == r, col].dropna() for r in razas])
    axb.set_xticks(range(1, len(razas) + 1), razas)
    axb.set_title(f"{col} por raza")
    axb.set_xlabel("raza")
    axb.set_ylabel(col)
    fig3.tight_layout()
    fig3
    return


if __name__ == "__main__":
    app.run()
