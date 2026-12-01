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
    # Unidad 2 · Medidas descriptivas y EDA

    Versión interactiva con los registros del tambo El Ombú. Explorás posición, dispersión, forma, outliers y las diferencias entre la tabla cruda y la limpia.
    """)
    return


@app.cell
def _(pd):
    import gzip
    import io
    from urllib.request import urlopen

    BASE_LIMPIO = "https://lucasjavierperez.github.io/CuencaDatos/datos/limpio/"
    BASE_CRUDO = "https://lucasjavierperez.github.io/CuencaDatos/datos/crudo/"

    def leer_csv(url, **kw):
        data = urlopen(url).read()
        if data[:2] == b"\x1f\x8b":
            data = gzip.decompress(data)
        return pd.read_csv(io.BytesIO(data), **kw)

    ctrl = leer_csv(BASE_LIMPIO + "tambo/control_lechero.csv", parse_dates=["fecha"])
    ctrl_crudo = leer_csv(BASE_CRUDO + "tambo/control_lechero.csv")
    return ctrl, ctrl_crudo


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Posición y dispersión bajo un valor extremo

    Mové un valor extremo en una muestra de 15 vacas de `litros_dia` para ver cómo la **media** y el **desvío estándar** se disparan mientras la **mediana** y el **IQR** resisten.
    """)
    return


@app.cell
def _(mo):
    extremo = mo.ui.slider(10, 275, value=24, step=1, label="Vaca #15 (litros/día)")
    extremo
    return (extremo,)


@app.cell
def _(extremo, mo, np, plt):
    base = np.array([14.6, 14.7, 15.5, 16.5, 16.6, 19.7, 19.8, 20.4, 21.4, 21.4, 21.6, 22.8, 23.4, 26.4])
    muestra = np.append(base, float(extremo.value))
    media = muestra.mean()
    mediana = np.median(muestra)
    desvio = muestra.std(ddof=1)
    q1, q3 = np.percentile(muestra, [25, 75])
    iqr = q3 - q1

    fig1, ax1 = plt.subplots(figsize=(8, 2.8))
    ax1.boxplot(muestra, vert=False, widths=0.45)
    ax1.axvline(media, color="#C2412D", linestyle="--", linewidth=2, label=f"Media = {media:.2f}")
    ax1.axvline(mediana, color="#2F6B47", linewidth=2, label=f"Mediana = {mediana:.2f}")
    ax1.set_xlabel("litros_dia (L)")
    ax1.set_yticks([])
    ax1.set_title("Muestra de 15 vacas con un valor móvil")
    ax1.legend(loc="upper right")
    fig1.tight_layout()

    mo.vstack([
        fig1,
        mo.md(
            f"**Media:** {media:.2f} L · **Mediana:** {mediana:.2f} L · "
            f"**Desvío s:** {desvio:.2f} L · **IQR:** {iqr:.2f} L"
        ),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. Forma, media vs mediana y outliers en El Ombú

    Elegí una variable de `control_lechero.csv` limpio para inspeccionar su histograma, su asimetría y cuántos outliers marca `1,5 × IQR`.
    """)
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Antes de calcular:** ¿la media del RCS (`rcs_miles_ml`) va a dar mayor, menor o parecida a la mediana?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    var_sel = mo.ui.dropdown(
        ["litros_dia", "grasa_pct", "proteina_pct", "dias_en_leche", "rcs_miles_ml"],
        value=None,
        label="Variable a explorar (elegí después de predecir)",
    )
    var_sel
    return (var_sel,)


@app.cell
def _(ctrl, mo, plt, var_sel):
    mo.stop(var_sel.value is None, mo.md("Elegí una variable en el menú de arriba para ver sus medidas e histograma."))
    col = var_sel.value
    s = ctrl[col].dropna()
    q1 = s.quantile(0.25)
    q3 = s.quantile(0.75)
    iqr = q3 - q1
    n_out = int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())

    fig2, ax2 = plt.subplots(figsize=(8, 3.5))
    ax2.hist(s, bins=35, edgecolor="white", color="#3E8E5F")
    ax2.axvline(s.mean(), color="#C2412D", linestyle="--", linewidth=2, label=f"Media = {s.mean():.2f}")
    ax2.axvline(s.median(), color="#161A22", linewidth=2, label=f"Mediana = {s.median():.2f}")
    ax2.set_title(f"Distribución de {col}")
    ax2.set_xlabel(col)
    ax2.set_ylabel("frecuencia")
    ax2.legend()
    fig2.tight_layout()

    mo.vstack([
        fig2,
        mo.md(
            f"**Media:** {s.mean():.2f} · **Mediana:** {s.median():.2f} · "
            f"**Desvío s:** {s.std():.2f} · **CV:** {100 * s.std() / s.mean():.1f} % · "
            f"**IQR:** {iqr:.2f} · **Asimetría:** {s.skew():.2f} · **Outliers (1,5×IQR):** {n_out}"
        ),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Auditoría crudo vs limpio

    Aunque `isna().sum()` dé cero, un archivo crudo puede esconder duplicados, errores de carga y meses faltantes.
    """)
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Pensalo:** Si `isna().sum()` da cero en todas las columnas de `control_lechero.csv`, ¿por qué igual falta información en la serie mensual?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    ver_eda = mo.ui.run_button(label="Auditar crudo vs limpio")
    ver_eda
    return (ver_eda,)


@app.cell
def _(ctrl, ctrl_crudo, mo, pd, ver_eda):
    mo.stop(not ver_eda.value, mo.md("Tocá el botón para correr la auditoría crudo vs limpio."))
    esperados = pd.period_range("2022-07", "2025-06", freq="M")
    presentes = ctrl["fecha"].dt.to_period("M").unique()
    faltantes = [str(m) for m in esperados if m not in presentes]
    dups = int(ctrl_crudo.duplicated().sum())
    errores_l = int((ctrl_crudo["litros_dia"] > 100).sum())
    fechas_barra = int(ctrl_crudo["fecha"].astype(str).str.contains("/").sum())

    mo.md(f"""
    - **Filas crudo / limpio:** {len(ctrl_crudo)} / {len(ctrl)}
    - **Duplicados exactos en crudo:** {dups}
    - **Fechas con formato `dd/mm/aaaa` en crudo:** {fechas_barra}
    - **Registros imposibles (> 100 L/día) en crudo:** {errores_l} (máximo = {ctrl_crudo['litros_dia'].max():.1f} L)
    - **Meses ausentes entre 2022-07 y 2025-06:** {", ".join(faltantes)}
    """)
    return


if __name__ == "__main__":
    app.run()
