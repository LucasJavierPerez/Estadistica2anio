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
    # Unidad 3 · Correlación y regresión descriptiva

    Versión interactiva con las campañas agrícolas de Los Talas (`campanas.csv` y `lotes.csv`) y registros del tambo El Ombú.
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

    camp = leer_csv(BASE + "agro/campanas.csv")
    lotes = leer_csv(BASE + "agro/lotes.csv")
    ctrl = leer_csv(BASE + "tambo/control_lechero.csv", parse_dates=["fecha"])
    tanque = leer_csv(BASE + "tambo/tanque_diario.csv", parse_dates=["fecha"])
    maiz = camp[camp["cultivo"] == "maiz"].merge(lotes, on="lote_id", how="left")
    return ctrl, maiz, tanque


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Regresión lineal simple: maíz en Los Talas

    Primero probá ajustar una recta a mano moviendo la ordenada $b_0$ y la pendiente $b_1$ sobre las 50 campañas de maíz.
    """)
    return


@app.cell
def _(mo):
    b0_s = mo.ui.slider(0, 9000, value=4500, step=50, label="Ordenada b₀")
    b1_s = mo.ui.slider(-2.0, 14.0, value=6.5, step=0.1, label="Pendiente b₁ (kg/ha por mm)")
    mo.hstack([b0_s, b1_s])
    return b0_s, b1_s


@app.cell
def _(b0_s, b1_s, maiz, mo, np, plt):
    x = maiz["lluvia_ciclo_mm"].to_numpy()
    y = maiz["rinde_kg_ha"].to_numpy()
    seq = (maiz["campana"] == "2022/23").to_numpy()
    yhat = b0_s.value + b1_s.value * x
    sse = float(np.sum((y - yhat) ** 2))
    sst = float(np.sum((y - y.mean()) ** 2))
    r2_manual = 1.0 - sse / sst

    fig1, ax1 = plt.subplots(figsize=(8, 4))
    ax1.scatter(x[~seq], y[~seq], color="#3E8E5F", label="Resto campañas")
    ax1.scatter(x[seq], y[seq], color="#C2412D", label="Sequía 2022/23")
    xs = np.linspace(x.min(), x.max(), 100)
    ax1.plot(xs, b0_s.value + b1_s.value * xs, color="#161A22", linewidth=2, label="Tu recta")
    ax1.set_xlabel("lluvia_ciclo_mm")
    ax1.set_ylabel("rinde_kg_ha")
    ax1.set_title("Maíz en Los Talas: probá ajustar la recta")
    ax1.legend()
    fig1.tight_layout()

    mo.vstack([
        fig1,
        mo.md(f"**Recta manual:** $\\hat{{y}} = {b0_s.value} + {b1_s.value:.1f}\\,x$ · **RMSE:** {np.sqrt(sse / len(y)):.0f} kg/ha · **R²:** {r2_manual:.3f}"),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. ¿Qué pasa si sacás la campaña de sequía 2022/23?

    Respondé primero la pregunta y recién después elegí qué ajuste calcular por mínimos cuadrados.
    """)
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Qué pasaría si:** ¿Qué pasaría con la pendiente si sacaras la campaña 2022/23?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    modo_ols = mo.ui.dropdown(
        ["Todas las campañas (n = 50)", "Sin sequía 2022/23 (n = 42)"],
        value=None,
        label="Ajuste por mínimos cuadrados (elegí después de responder)",
    )
    modo_ols
    return (modo_ols,)


@app.cell
def _(maiz, mo, modo_ols, np, plt):
    mo.stop(modo_ols.value is None, mo.md("Elegí una opción para calcular la recta de mínimos cuadrados y sus residuos."))
    sub = maiz if "50" in modo_ols.value else maiz[maiz["campana"] != "2022/23"]
    x_s = sub["lluvia_ciclo_mm"].to_numpy()
    y_s = sub["rinde_kg_ha"].to_numpy()
    b1, b0 = np.polyfit(x_s, y_s, 1)
    yhat_s = b0 + b1 * x_s
    e_s = y_s - yhat_s
    r_val = float(np.corrcoef(x_s, y_s)[0, 1])
    rho_val = float(sub["lluvia_ciclo_mm"].corr(sub["rinde_kg_ha"], method="spearman"))

    fig2, (ax_sc, ax_re) = plt.subplots(1, 2, figsize=(11, 3.8))
    ax_sc.scatter(x_s, y_s, color="#3E8E5F")
    xs = np.linspace(x_s.min(), x_s.max(), 100)
    ax_sc.plot(xs, b0 + b1 * xs, color="#161A22", linewidth=2)
    ax_sc.set_title(f"{modo_ols.value}")
    ax_sc.set_xlabel("lluvia_ciclo_mm")
    ax_sc.set_ylabel("rinde_kg_ha")

    ax_re.axhline(0, color="#161A22", linestyle="--")
    ax_re.scatter(yhat_s, e_s, color="#E0972E")
    ax_re.set_title("Residuos vs predichos")
    ax_re.set_xlabel("predicho (kg/ha)")
    ax_re.set_ylabel("residuo")
    fig2.tight_layout()

    mo.vstack([
        fig2,
        mo.md(
            f"**Recta OLS:** $\\hat{{y}} = {b0:.1f} + {b1:.3f}\\,x$ · "
            f"**Pearson r:** {r_val:.3f} · **Spearman ρ:** {rho_val:.3f} · **R²:** {r_val**2:.3f}"
        ),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Otras relaciones de la cuenca (lineal vs curva)

    Compará la relación térmica en el tanque diario contra la curva de lactancia en el control lechero.
    """)
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Antes de ejecutar:** En la relación entre `dias_en_leche` y `litros_dia` del tambo, ¿esperás que Pearson y Spearman den iguales o distintos? ¿Por qué?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    par_sel = mo.ui.dropdown(
        ["Tanque: temp_max vs litros_remitidos", "Tambo: dias_en_leche vs litros_dia"],
        value=None,
        label="Par de variables a explorar",
    )
    par_sel
    return (par_sel,)


@app.cell
def _(ctrl, mo, np, par_sel, plt, tanque):
    mo.stop(par_sel.value is None, mo.md("Elegí un par de variables para ver dispersión, correlación y residuos."))
    if "Tanque" in par_sel.value:
        df_p = tanque
        cx, cy = "temp_max", "litros_remitidos"
    else:
        df_p = ctrl.sample(800, random_state=1)
        cx, cy = "dias_en_leche", "litros_dia"

    x_p = df_p[cx].to_numpy()
    y_p = df_p[cy].to_numpy()
    b1_p, b0_p = np.polyfit(x_p, y_p, 1)
    r_p = float(df_p[cx].corr(df_p[cy], method="pearson"))
    rho_p = float(df_p[cx].corr(df_p[cy], method="spearman"))

    fig3, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.8))
    a1.scatter(x_p, y_p, alpha=0.45, s=16, color="#3E8E5F")
    xs_p = np.linspace(x_p.min(), x_p.max(), 100)
    a1.plot(xs_p, b0_p + b1_p * xs_p, color="#161A22", linewidth=2)
    a1.set_title(f"{cy} ~ {cx}")
    a1.set_xlabel(cx)
    a1.set_ylabel(cy)

    yh_p = b0_p + b1_p * x_p
    a2.axhline(0, color="#161A22", linestyle="--")
    a2.scatter(yh_p, y_p - yh_p, alpha=0.45, s=16, color="#E0972E")
    a2.set_title("Residuos vs predichos")
    a2.set_xlabel("predicho")
    a2.set_ylabel("residuo")
    fig3.tight_layout()

    mo.vstack([
        fig3,
        mo.md(f"**Pearson r:** {r_p:.3f} · **Spearman ρ:** {rho_p:.3f} · **R²:** {r_p**2:.3f}"),
    ])
    return


if __name__ == "__main__":
    app.run()
