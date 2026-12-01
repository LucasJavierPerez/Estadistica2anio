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
    # Unidad 7 · Control estadístico de procesos

    Versión interactiva para comparar límites de **Fase I vs todo el período** en el tanque de El Ombú (`tanque_diario.csv`) y revisar los gráficos **$\bar{X}$, $R$** de `control_peso.csv`.
    """)
    return


@app.cell
def _(pd):
    import gzip
    import io
    from urllib.request import urlopen

    BASE = "https://lucasjavierperez.github.io/CuencaDatos/datos/limpio/"

    def leer_csv(url, **kw):
        data = urlopen(url).read()
        if data[:2] == b"\x1f\x8b":
            data = gzip.decompress(data)
        return pd.read_csv(io.BytesIO(data), **kw)

    tanque = leer_csv(BASE + "tambo/tanque_diario.csv", parse_dates=["fecha"])
    peso = leer_csv(BASE + "planta/control_peso.csv", parse_dates=["fecha_hora"])
    return peso, tanque


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Gráfico de control semanal del tanque (`tanque_diario.csv`)

    Elegí cómo calcular la línea central y los límites $\pm 3\sigma$ **después** de pensar la pregunta.
    """)
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Pensalo:** ¿Qué pasaría si calcularas los límites de control usando también las semanas del brote?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    modo_lim = mo.ui.dropdown(
        ["Fase I (hasta 2023-06-30)", "Todo el período (incluye el brote)"],
        value=None,
        label="Base para calcular los límites (elegí después de pensar)",
    )
    mostrar_spec = mo.ui.checkbox(value=True, label="Mostrar límite de especificación (400)")
    mo.hstack([modo_lim, mostrar_spec])
    return modo_lim, mostrar_spec


@app.cell
def _(mo, modo_lim, mostrar_spec, plt, tanque):
    mo.stop(modo_lim.value is None, mo.md("Elegí cómo calcular los límites arriba para ver el gráfico de control."))
    w_rcs = tanque.set_index("fecha")["rcs_tanque"].resample("W").mean()
    base = w_rcs[w_rcs.index <= "2023-06-30"] if "Fase I" in modo_lim.value else w_rcs
    lc = float(base.mean())
    sd = float(base.std(ddof=1))
    lsc = lc + 3 * sd
    lic = max(0.0, lc - 3 * sd)
    fuera = w_rcs[(w_rcs > lsc) | (w_rcs < lic)]

    fig1, ax1 = plt.subplots(figsize=(9, 3.6))
    ax1.plot(w_rcs.index, w_rcs.values, color="#161A22", linewidth=1.3, label="RCS semanal")
    ax1.scatter(fuera.index, fuera.values, color="#C2412D", zorder=4, label=f"Fuera de control ({len(fuera)})")
    ax1.axhline(lc, color="#2F6B47", linewidth=1.4, label=f"LC = {lc:.1f}")
    ax1.axhline(lsc, color="#C2412D", linestyle="--", linewidth=1.6, label=f"LSC = {lsc:.1f}")
    ax1.axhline(lic, color="#C2412D", linestyle="--", linewidth=1.2)
    if mostrar_spec.value:
        ax1.axhline(400, color="#E0972E", linestyle=":", linewidth=1.5, label="Especificación = 400")
    ax1.set_title(f"RCS semanal · {modo_lim.value}")
    ax1.set_ylabel("miles/ml")
    ax1.legend(ncol=2, fontsize=8.5)
    fig1.tight_layout()
    mo.vstack([
        fig1,
        mo.md(f"**LC:** {lc:.1f} · **Desvío s:** {sd:.1f} · **LSC:** {lsc:.1f} · **Semanas fuera de control:** {len(fuera)} / {len(w_rcs)}"),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. Gráficos $\bar{X}$ y $R$ en la línea 1 (`control_peso.csv`)

    Subgrupos de $n = 5$ sachets con límites calibrados en Fase I (`<= 2023-06-30`). Elegí un mes para inspeccionar.
    """)
    return


@app.cell
def _(mo):
    mes_l1 = mo.ui.dropdown(
        ["2023-05 (estable)", "2023-10 (descalibración)", "2024-03 (estable)"],
        value="2023-10 (descalibración)",
        label="Mes a inspeccionar en Línea 1",
    )
    mes_l1
    return (mes_l1,)


@app.cell
def _(mes_l1, mo, peso, plt):
    l1 = peso[peso["linea"] == 1]
    sub = l1.groupby(["fecha_hora", "muestra_id"])["peso_g"].agg(
        xbar="mean",
        R=lambda s: s.max() - s.min(),
    ).reset_index()
    f1 = sub[sub["fecha_hora"] <= "2023-06-30"]
    xbarbar, rbar = float(f1["xbar"].mean()), float(f1["R"].mean())
    lsc_x, lic_x = xbarbar + 0.577 * rbar, xbarbar - 0.577 * rbar
    lsc_r = 2.114 * rbar

    ym = mes_l1.value[:7]
    vista = sub[sub["fecha_hora"].dt.strftime("%Y-%m") == ym]

    fig2, (ax_x, ax_r) = plt.subplots(2, 1, figsize=(9, 4.6), sharex=True)
    ax_x.plot(vista["fecha_hora"], vista["xbar"], marker="o", markersize=3, color="#161A22")
    ax_x.axhline(xbarbar, color="#2F6B47")
    ax_x.axhline(lsc_x, color="#C2412D", linestyle="--")
    ax_x.axhline(lic_x, color="#C2412D", linestyle="--")
    ax_x.set_ylabel("X̄ (g)")
    ax_x.set_title(f"Línea 1 · {mes_l1.value}")

    ax_r.plot(vista["fecha_hora"], vista["R"], marker="o", markersize=3, color="#E0972E")
    ax_r.axhline(rbar, color="#2F6B47")
    ax_r.axhline(lsc_r, color="#C2412D", linestyle="--")
    ax_r.set_ylabel("R (g)")
    fig2.tight_layout()

    n_out_x = int(((vista["xbar"] > lsc_x) | (vista["xbar"] < lic_x)).sum())
    n_out_r = int((vista["R"] > lsc_r).sum())
    mo.vstack([
        fig2,
        mo.md(f"**Límites Fase I X̄:** [{lic_x:.2f}, {lsc_x:.2f}] g · **LSC R:** {lsc_r:.2f} g · **Fuera en el mes:** {n_out_x} en X̄, {n_out_r} en R"),
    ])
    return


if __name__ == "__main__":
    app.run()
