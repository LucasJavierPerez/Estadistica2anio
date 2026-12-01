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
    # Unidad 9 · Regresión múltiple y ANOVA

    Versión interactiva para explorar **regresión múltiple y multicolinealidad (VIF)** en maíz de Los Talas (`campanas.csv` + `lotes.csv`) y **ANOVA de un factor** en `ensayo_hibridos.csv` y `produccion_turnos.csv`.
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
    hib = leer_csv(BASE + "agro/ensayo_hibridos.csv")
    turnos = leer_csv(BASE + "planta/produccion_turnos.csv")
    maiz = camp[camp["cultivo"] == "maiz"].merge(lotes, on="lote_id")
    return hib, maiz, turnos


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Regresión múltiple y multicolinealidad (`VIF`) en maíz

    Respondé primero la predicción sobre qué pasa al juntar `fert_n_kg_ha` e `indice_productividad`, y después activá el ajuste múltiple.
    """)
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Antes de ejecutar:** Como en Los Talas `fert_n_kg_ha` e `indice_productividad` tienen correlación `r = 0,808`, ¿qué creés que pasa con el `p`-valor de `indice_productividad` cuando lo ponés junto con `fert_n_kg_ha` en la misma regresión?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    modelo_sel = mo.ui.dropdown(
        [
            "Simple: rinde ~ lluvia",
            "Sin suelo: rinde ~ lluvia + fert_n",
            "Completo: rinde ~ lluvia + fert_n + indice_productividad",
            "Con dummy sequía: lluvia + fert_n + IP + sequía 2022/23",
        ],
        value=None,
        label="Especificación del modelo (elegí después de predecir)",
    )
    modelo_sel
    return (modelo_sel,)


@app.cell
def _(maiz, mo, modelo_sel, np, pd, plt):
    mo.stop(modelo_sel.value is None, mo.md("Elegí una especificación arriba para ver coeficientes, R² ajustado, VIF y residuos."))
    df = maiz.copy()
    df["dummy_sequia"] = (df["campana"] == "2022/23").astype(float)

    if modelo_sel.value.startswith("Simple"):
        cols = ["lluvia_ciclo_mm"]
    elif modelo_sel.value.startswith("Sin suelo"):
        cols = ["lluvia_ciclo_mm", "fert_n_kg_ha"]
    elif modelo_sel.value.startswith("Completo"):
        cols = ["lluvia_ciclo_mm", "fert_n_kg_ha", "indice_productividad"]
    else:
        cols = ["lluvia_ciclo_mm", "fert_n_kg_ha", "indice_productividad", "dummy_sequia"]

    X = np.column_stack([np.ones(len(df)), df[cols].to_numpy(dtype=float)])
    y = df["rinde_kg_ha"].to_numpy(dtype=float)
    n, p = X.shape
    k_pred = p - 1
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    yhat = X @ beta
    res = y - yhat
    ss_res = float(np.sum(res ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - ss_res / ss_tot
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / (n - k_pred - 1)
    s2 = ss_res / (n - p)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    t_vals = beta / se

    vifs = []
    for i, c in enumerate(cols):
        if len(cols) == 1:
            vifs.append(1.0)
        else:
            otras = [o for o in cols if o != c]
            Xo = np.column_stack([np.ones(n), df[otras].to_numpy(dtype=float)])
            yo = df[c].to_numpy(dtype=float)
            bo, *_ = np.linalg.lstsq(Xo, yo, rcond=None)
            r2j = 1.0 - np.sum((yo - Xo @ bo) ** 2) / np.sum((yo - yo.mean()) ** 2)
            vifs.append(1.0 / (1.0 - r2j))

    tabla = pd.DataFrame({
        "termino": ["intercepto"] + cols,
        "coef": np.round(beta, 3),
        "SE": np.round(se, 3),
        "t": np.round(t_vals, 2),
        "VIF": [None] + [round(v, 2) for v in vifs],
    })

    fig1, ax1 = plt.subplots(figsize=(8.2, 3.3))
    ax1.scatter(yhat, res, color="#3E8E5F", alpha=0.8)
    ax1.axhline(0, color="#C2412D", linestyle="--")
    ax1.set_title(f"{modelo_sel.value} · R² = {r2:.3f} · R² adj = {r2_adj:.3f}")
    ax1.set_xlabel("rinde ajustado (kg/ha)")
    ax1.set_ylabel("residuo (kg/ha)")
    fig1.tight_layout()

    mo.vstack([
        tabla,
        fig1,
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. ANOVA de un factor: experimento vs datos observacionales

    Compará `ensayo_hibridos.csv` (20 parcelas experimentales) contra la tasa de defectos por turno en `produccion_turnos.csv` (9.864 turnos observados).
    """)
    return


@app.cell
def _(mo):
    ds_anova = mo.ui.dropdown(
        ["Ensayo de híbridos (agro)", "Defectos por turno (planta)"],
        value="Ensayo de híbridos (agro)",
        label="Dataset para ANOVA",
    )
    ds_anova
    return (ds_anova,)


@app.cell
def _(ds_anova, hib, mo, np, pd, plt, turnos):
    if "híbridos" in ds_anova.value:
        nombres = sorted(hib["hibrido"].unique())
        grupos = [hib.loc[hib["hibrido"] == h, "rinde_kg_ha"].to_numpy() for h in nombres]
        ylab = "rinde (kg/ha)"
    else:
        t_df = turnos.copy()
        t_df["tasa_pct"] = 100 * t_df["defectuosos"] / t_df["unidades_producidas"]
        nombres = ["mañana", "tarde", "noche"]
        grupos = [t_df.loc[t_df["turno"] == t, "tasa_pct"].to_numpy() for t in nombres]
        ylab = "defectuosos (%)"

    N = sum(len(g) for g in grupos)
    k = len(grupos)
    grand_mean = np.concatenate(grupos).mean()
    ssb = sum(len(g) * (g.mean() - grand_mean) ** 2 for g in grupos)
    ssw = sum(np.sum((g - g.mean()) ** 2) for g in grupos)
    msb = ssb / (k - 1)
    msw = ssw / (N - k)
    F = msb / msw

    res_g = pd.DataFrame([
        {"grupo": nom, "n": len(g), "media": round(float(g.mean()), 3), "std": round(float(g.std(ddof=1)), 3)}
        for nom, g in zip(nombres, grupos)
    ])

    fig2, ax2 = plt.subplots(figsize=(8.2, 3.4))
    ax2.boxplot(grupos, tick_labels=nombres)
    ax2.set_ylabel(ylab)
    ax2.set_title(f"{ds_anova.value} · F = {F:.2f} (gl = {k-1}, {N-k})")
    fig2.tight_layout()

    mo.vstack([res_g, fig2])
    return


if __name__ == "__main__":
    app.run()
