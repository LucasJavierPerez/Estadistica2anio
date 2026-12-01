import marimo

__generated_with = "0.23.8"
app = marimo.App(width="medium")


@app.cell
def _():
    import math
    import marimo as mo
    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt

    return math, mo, np, pd, plt


@app.cell
def _(mo):
    mo.md(r"""
    # Unidad 6 · Continuas, fiabilidad y Teorema Central del Límite

    Versión interactiva con los registros de Lácteos del Arroyo (`control_peso.csv` y `fallas_equipos.csv`). Movés los controles después de hacer tu predicción.
    """)
    return


@app.cell
def _(pd):
    import gzip
    import io
    from urllib.request import urlopen

    BASE = "https://lucasjavierperez.github.io/CuencaDatos/datos/limpio/planta/"

    def leer_csv(url, **kw):
        data = urlopen(url).read()
        if data[:2] == b"\x1f\x8b":
            data = gzip.decompress(data)
        return pd.read_csv(io.BytesIO(data), **kw)

    peso = leer_csv(BASE + "control_peso.csv", parse_dates=["fecha_hora"])
    fallas = leer_csv(BASE + "fallas_equipos.csv", parse_dates=["fecha_hora"])
    return fallas, peso


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Peso de sachets y Teorema Central del Límite (TCL)

    En `control_peso.csv` (`linea != 1`) tenemos `65.760` sachets medidos en dos cabezales (A y B). Agrupando por subgrupo (`muestra_id`) obtenemos `13.152` promedios de 5 sachets.
    """)
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Antes de graficar:** ¿cómo creés que va a ser el histograma de los promedios de 5 sachets?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    vista_peso = mo.ui.dropdown(
        ["Solo sachets individuales", "Individuales vs promedios de 5 sachets"],
        value=None,
        label="Qué graficar (elegí después de predecir)",
    )
    vista_peso
    return (vista_peso,)


@app.cell
def _(math, mo, np, peso, plt, vista_peso):
    mo.stop(vista_peso.value is None, mo.md("Elegí una vista arriba después de responder tu predicción."))
    p_ok = peso[peso["linea"] != 1]
    medias5 = p_ok.groupby(["fecha_hora", "linea", "muestra_id"])["peso_g"].mean()

    fig1, ax1 = plt.subplots(figsize=(8.2, 3.6))
    ax1.hist(p_ok["peso_g"], bins=45, density=True, alpha=0.55, color="#4A82C6", edgecolor="white", label="Individuales (n=1)")
    if "promedios" in vista_peso.value:
        ax1.hist(medias5, bins=38, density=True, alpha=0.75, color="#3E8E5F", edgecolor="white", label="Promedios de 5 sachets")
        sd_teo1 = float(p_ok["peso_g"].std(ddof=1)) / math.sqrt(5)
        mu_p = float(medias5.mean())
        xs1 = np.linspace(float(medias5.min()), float(medias5.max()), 180)
        ys1 = np.exp(-0.5 * ((xs1 - mu_p) / sd_teo1) ** 2) / (sd_teo1 * math.sqrt(2 * math.pi))
        ax1.plot(xs1, ys1, color="#C2412D", linewidth=2, label="Normal TCL teórica")
        resumen = f"Desvío individuales = {p_ok['peso_g'].std(ddof=1):.2f} g · Desvío medias de 5 = {medias5.std(ddof=1):.2f} g (σ/√5 = {sd_teo1:.2f} g)"
    else:
        resumen = f"Media = {p_ok['peso_g'].mean():.2f} g · Desvío = {p_ok['peso_g'].std(ddof=1):.2f} g"

    ax1.set_xlabel("peso (g)")
    ax1.set_ylabel("densidad")
    ax1.set_title(vista_peso.value)
    ax1.legend()
    fig1.tight_layout()
    mo.vstack([fig1, mo.md(resumen)])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. Fiabilidad y supervivencia en `fallas_equipos.csv`

    Una distribución Exponencial pura tiene $CV = \sigma / \mu = 1$ y función de supervivencia $R(t) = e^{-t / \mu}$.
    """)
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Antes de ejecutar:** Conociendo los 5 equipos de la planta (`ENV-1`, `ENV-2`, `ENV-3`, `HOMO-1`, `PAST-1`), ¿esperás que todos tengan `CV ≈ 1` como una exponencial pura o alguno se va a apartar fuerte?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    eq_sel = mo.ui.dropdown(
        ["ENV-1", "ENV-2", "ENV-3", "HOMO-1", "PAST-1"],
        value=None,
        label="Equipo (elegí después de predecir)",
    )
    eq_sel
    return (eq_sel,)


@app.cell
def _(eq_sel, fallas, mo, np, pd, plt):
    mo.stop(eq_sel.value is None, mo.md("Elegí un equipo para comparar su supervivencia empírica contra la Exponencial."))
    filas = []
    for eq, g in fallas.groupby("equipo_id"):
        h = g["horas_desde_ultima_falla"]
        filas.append({
            "equipo": eq,
            "n": len(h),
            "media_h": round(float(h.mean()), 1),
            "std_h": round(float(h.std(ddof=1)), 1),
            "CV": round(float(h.std(ddof=1) / h.mean()), 2),
        })

    t = np.sort(fallas.loc[fallas["equipo_id"] == eq_sel.value, "horas_desde_ultima_falla"].to_numpy())
    surv_emp = 1.0 - np.arange(1, len(t) + 1) / (len(t) + 1)
    t_grid = np.linspace(0, t.max(), 200)
    surv_exp = np.exp(-t_grid / t.mean())

    fig2, ax2 = plt.subplots(figsize=(8.2, 3.5))
    ax2.step(t, surv_emp, where="post", color="#3E8E5F", linewidth=2, label="R(t) empírica")
    ax2.plot(t_grid, surv_exp, "--", color="#C2412D", linewidth=2, label=f"Exponencial (μ={t.mean():.1f} h)")
    ax2.set_title(f"{eq_sel.value}: supervivencia vs Exponencial (CV = {t.std(ddof=1)/t.mean():.2f})")
    ax2.set_xlabel("horas desde última falla")
    ax2.set_ylabel("R(t) = P(T > t)")
    ax2.legend()
    fig2.tight_layout()
    mo.vstack([fig2, pd.DataFrame(filas)])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Simulador del TCL sobre `ENV-2`

    Remuestreá `ENV-2` con tamaño de muestra $n$ para comprobar a partir de qué $n$ el promedio muestral se vuelve aproximadamente normal.
    """)
    return


@app.cell
def _(mo):
    n_tcl = mo.ui.slider(2, 60, value=10, step=1, label="Tamaño de muestra n")
    n_tcl
    return (n_tcl,)


@app.cell
def _(fallas, math, mo, n_tcl, np, plt):
    env2 = fallas.loc[fallas["equipo_id"] == "ENV-2", "horas_desde_ultima_falla"].to_numpy()
    n = n_tcl.value
    rng = np.random.default_rng(7)
    medias = np.array([rng.choice(env2, size=n, replace=True).mean() for _ in range(1500)])
    mu_e = float(env2.mean())
    sd_teo = float(env2.std(ddof=1)) / math.sqrt(n)

    fig3, ax3 = plt.subplots(figsize=(8.2, 3.4))
    ax3.hist(medias, bins=30, density=True, color="#3E8E5F", alpha=0.75, edgecolor="white", label="Medias simuladas")
    xs = np.linspace(float(medias.min()), float(medias.max()), 160)
    ys = np.exp(-0.5 * ((xs - mu_e) / sd_teo) ** 2) / (sd_teo * math.sqrt(2 * math.pi))
    ax3.plot(xs, ys, color="#C2412D", linewidth=2, label="Normal TCL")
    ax3.set_title(f"ENV-2 · 1.500 muestras de tamaño n = {n}")
    ax3.set_xlabel("promedio muestral (horas)")
    ax3.set_ylabel("densidad")
    ax3.legend()
    fig3.tight_layout()
    mo.vstack([
        fig3,
        mo.md(f"**Desvío simulado:** {medias.std(ddof=1):.2f} h · **Teórico σ/√n:** {sd_teo:.2f} h"),
    ])
    return


if __name__ == "__main__":
    app.run()
