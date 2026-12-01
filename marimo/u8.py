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
    # Unidad 8 · Inferencia estadística

    Versión interactiva para experimentar con **bootstrap y permutaciones** (`ensayo_fungicida.csv`), **Kruskal-Wallis** en RCS (`control_lechero.csv`), y **actualización bayesiana Beta–Binomial** (`ensayo_film.csv`).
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

    fung = leer_csv(BASE + "agro/ensayo_fungicida.csv")
    film = leer_csv(BASE + "planta/ensayo_film.csv")
    ctrl = leer_csv(BASE + "tambo/control_lechero.csv")
    vacas = leer_csv(BASE + "tambo/vacas.csv")
    return ctrl, film, fung, vacas


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Bootstrap y prueba de permutaciones (`ensayo_fungicida.csv`)

    Elegí cuántas remuestras simular para construir el IC bootstrap y verificar el $p$-valor por permutación de signos.
    """)
    return


@app.cell
def _(mo):
    n_boot = mo.ui.slider(500, 10000, value=3000, step=500, label="Cantidad de remuestras")
    n_boot
    return (n_boot,)


@app.cell
def _(fung, mo, n_boot, np, plt):
    diff = (fung["rinde_con_kg_ha"] - fung["rinde_sin_kg_ha"]).to_numpy()
    obs_mean = float(diff.mean())
    rng = np.random.default_rng(42)
    B = n_boot.value
    boot = np.array([rng.choice(diff, size=len(diff), replace=True).mean() for _ in range(B)])
    ic_lo, ic_hi = np.percentile(boot, [2.5, 97.5])
    signs = rng.choice([-1, 1], size=(B, len(diff)))
    perm_means = (signs * diff).mean(axis=1)
    p_perm = float(np.mean(np.abs(perm_means) >= abs(obs_mean)))

    fig1, ax1 = plt.subplots(figsize=(8.2, 3.4))
    ax1.hist(boot, bins=32, color="#3E8E5F", alpha=0.8, edgecolor="white")
    ax1.axvline(ic_lo, color="#C2412D", linestyle="--", label=f"IC 95 %: [{ic_lo:.1f}, {ic_hi:.1f}]")
    ax1.axvline(ic_hi, color="#C2412D", linestyle="--")
    ax1.axvline(0, color="#161A22", linewidth=1.5, label="H₀: diff = 0")
    ax1.set_title(f"Bootstrap ({B} remuestras) · media = {obs_mean:.1f} kg/ha")
    ax1.set_xlabel("diferencia media (kg/ha)")
    ax1.legend()
    fig1.tight_layout()
    mo.vstack([
        fig1,
        mo.md(f"**IC 95 % Bootstrap:** ({ic_lo:.1f}, {ic_hi:.1f}) kg/ha · **p-valor por permutación:** {p_perm:.4f}"),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. Test no paramétrico de RCS por raza (`control_lechero.csv`)

    Hacé tu predicción antes de correr el test de **Kruskal-Wallis**.
    """)
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Antes de ejecutar:** Mirando los valores típicos del RCS en el tambo, ¿esperás encontrar diferencias estadísticamente significativas en la distribución de RCS entre las tres razas (Holando, Jersey y Cruza)?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    btn_kw = mo.ui.run_button(label="Ejecutar Kruskal-Wallis en RCS por raza")
    btn_kw
    return (btn_kw,)


@app.cell
def _(btn_kw, ctrl, math, mo, np, pd, vacas):
    mo.stop(not btn_kw.value, mo.md("Tocá el botón después de responder tu predicción."))
    cv = ctrl.merge(vacas[["vaca_id", "raza"]], on="vaca_id")
    cv["rango"] = cv["rcs_miles_ml"].rank()
    N = len(cv)
    grupos = cv.groupby("raza")["rango"]
    H = (12.0 / (N * (N + 1))) * sum(len(g) * (g.mean() - (N + 1) / 2) ** 2 for _, g in grupos) - 3 * (N + 1)
    # Chi-cuadrado con gl = 2: sf(H) = exp(-H/2) exacto para df = 2!
    p_kw = math.exp(-H / 2.0)

    resumen = cv.groupby("raza")["rcs_miles_ml"].agg(["count", "median", "mean"]).round(1).reset_index()
    mo.vstack([
        resumen,
        mo.md(f"**Kruskal-Wallis (df = 2):** H = {H:.3f} · **p-valor ≈** {p_kw:.4f}"),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Actualización bayesiana Beta–Binomial en `ensayo_film.csv`

    Combiná un prior $\text{Beta}(\alpha_0, \beta_0)$ con los datos reales de los proveedores A (`4.142 / 800.000`) y B (`3.381 / 800.000`). Para modelos más complejos en Python se usa **PyMC**.
    """)
    return


@app.cell
def _(mo):
    fuerza_prior = mo.ui.slider(10, 50000, value=400, step=100, label="Peso del prior (α₀ + β₀) centrado en 0,50 %")
    fuerza_prior
    return (fuerza_prior,)


@app.cell
def _(film, fuerza_prior, math, mo, np, plt):
    res = film.groupby("proveedor_film")[["unidades", "defectuosos"]].sum()
    a0 = 0.005 * fuerza_prior.value
    b0 = fuerza_prior.value - a0

    xs = np.linspace(0.0035, 0.0062, 300)

    def beta_pdf(grid, a, b):
        log_norm = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
        return np.exp((a - 1) * np.log(grid) + (b - 1) * np.log(1 - grid) - log_norm)

    k_a, n_a = int(res.loc["A", "defectuosos"]), int(res.loc["A", "unidades"])
    k_b, n_b = int(res.loc["B", "defectuosos"]), int(res.loc["B", "unidades"])
    ya = beta_pdf(xs, a0 + k_a, b0 + n_a - k_a)
    yb = beta_pdf(xs, a0 + k_b, b0 + n_b - k_b)

    fig2, ax2 = plt.subplots(figsize=(8.2, 3.4))
    ax2.plot(100 * xs, ya, color="#C2412D", linewidth=2, label="Posterior A")
    ax2.plot(100 * xs, yb, color="#3E8E5F", linewidth=2, label="Posterior B")
    ax2.set_xlabel("tasa de defectos (%)")
    ax2.set_ylabel("densidad posterior")
    ax2.set_title(f"Prior con peso {fuerza_prior.value} vs 800.000 sachets por proveedor")
    ax2.legend()
    fig2.tight_layout()

    mean_a = 100 * (a0 + k_a) / (a0 + b0 + n_a)
    mean_b = 100 * (a0 + k_b) / (a0 + b0 + n_b)
    mo.vstack([
        fig2,
        mo.md(f"**Media posterior A:** {mean_a:.4f} % · **Media posterior B:** {mean_b:.4f} %"),
    ])
    return


if __name__ == "__main__":
    app.run()
