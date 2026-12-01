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
    # Unidad 5 · Variables aleatorias discretas

    Versión interactiva para explorar las distribuciones **Binomial**, **Geométrica / Pascal** y **Poisson** y contrastarlas con los datos de la planta Lácteos del Arroyo y del tambo El Ombú.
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

    film = leer_csv(BASE + "planta/ensayo_film.csv")
    fallas = leer_csv(BASE + "planta/fallas_equipos.csv", parse_dates=["fecha_hora"])
    sanidad = leer_csv(BASE + "tambo/sanidad.csv", parse_dates=["fecha"])
    return fallas, film, sanidad


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Explorador de modelos discretos teóricos

    Elegí una familia y mové sus parámetros para ver cómo cambian la forma, la esperanza $E[X]$ y la varianza $\text{Var}(X)$.
    """)
    return


@app.cell
def _(mo):
    modelo = mo.ui.dropdown(["Binomial B(n, p)", "Pascal / Geométrica BN(r, p)", "Poisson(λ)"], value="Binomial B(n, p)", label="Modelo")
    p_n = mo.ui.slider(5, 45, value=20, label="n (Binomial) o r (Pascal)")
    p_p = mo.ui.slider(0.05, 0.90, value=0.25, step=0.01, label="p (probabilidad)")
    p_lam = mo.ui.slider(0.3, 10.0, value=3.05, step=0.05, label="λ (Poisson)")
    mo.vstack([modelo, mo.hstack([p_n, p_p, p_lam])])
    return modelo, p_lam, p_n, p_p


@app.cell
def _(math, mo, modelo, np, p_lam, p_n, p_p, plt):
    if "Binomial" in modelo.value:
        n = p_n.value
        p = p_p.value
        ks = np.arange(0, n + 1)
        probs = np.array([math.comb(n, int(k)) * (p ** k) * ((1 - p) ** (n - k)) for k in ks])
        ex, vx = n * p, n * p * (1 - p)
        titulo = f"Binomial B(n={n}, p={p:.2f})"
    elif "Pascal" in modelo.value:
        r = max(1, min(8, p_n.value))
        p = max(0.08, p_p.value)
        ex, vx = r / p, r * (1 - p) / (p ** 2)
        k_max = min(80, max(20, int(ex + 3.5 * math.sqrt(vx))))
        ks = np.arange(r, k_max + 1)
        probs = np.array([math.comb(int(k) - 1, r - 1) * (p ** r) * ((1 - p) ** (k - r)) for k in ks])
        titulo = f"Geométrica(p={p:.2f})" if r == 1 else f"Pascal BN(r={r}, p={p:.2f})"
    else:
        lam = p_lam.value
        k_max = max(10, int(lam + 4 * math.sqrt(lam)))
        ks = np.arange(0, k_max + 1)
        probs = np.array([math.exp(-lam) * (lam ** int(k)) / math.factorial(int(k)) for k in ks])
        ex, vx = lam, lam
        titulo = f"Poisson(λ={lam:.2f})"

    fig1, ax1 = plt.subplots(figsize=(8, 3.4))
    ax1.bar(ks, probs, color="#3E8E5F", edgecolor="white")
    ax1.axvline(ex, color="#E0972E", linestyle="--", linewidth=2, label=f"E[X] = {ex:.2f}")
    ax1.set_title(titulo)
    ax1.set_xlabel("k")
    ax1.set_ylabel("P(X = k)")
    ax1.legend()
    fig1.tight_layout()

    mo.vstack([
        fig1,
        mo.md(f"**E[X]:** {ex:.2f} · **Var(X):** {vx:.2f} · **Desvío σ:** {math.sqrt(vx):.2f}"),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. Ensayo de film en planta (`ensayo_film.csv`): Binomial y Pascal
    """)
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Antes de ejecutar:** En `ensayo_film.csv` cada lote tiene `n = 20.000` sachets y una tasa cerca de 0,4 %–0,5 %: ¿el histograma de defectuosos por lote va a ser una aguja pegada al cero o una campana centrada alrededor de 85–104?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    btn_film = mo.ui.run_button(label="Analizar ensayo_film.csv")
    btn_film
    return (btn_film,)


@app.cell
def _(btn_film, film, mo, pd, plt):
    mo.stop(not btn_film.value, mo.md("Tocá el botón para ver la comparación entre proveedor A y proveedor B."))
    filas = []
    for prov, g in film.groupby("proveedor_film"):
        p_hat = float(g["defectuosos"].sum() / g["unidades"].sum())
        filas.append({
            "proveedor": prov,
            "lotes": len(g),
            "p_hat": round(p_hat, 5),
            "media_obs": round(float(g["defectuosos"].mean()), 2),
            "E_binom": round(20000 * p_hat, 2),
            "var_obs": round(float(g["defectuosos"].var(ddof=1)), 2),
            "Var_binom": round(20000 * p_hat * (1 - p_hat), 2),
        })

    fig2, ax2 = plt.subplots(figsize=(8, 3.4))
    for prov, col in [("A", "#C2412D"), ("B", "#3E8E5F")]:
        ax2.hist(film.loc[film["proveedor_film"] == prov, "defectuosos"], bins=10, alpha=0.65, color=col, edgecolor="white", label=f"Proveedor {prov}")
    ax2.set_title("Defectuosos por lote (n = 20.000)")
    ax2.set_xlabel("defectuosos")
    ax2.set_ylabel("lotes")
    ax2.legend()
    fig2.tight_layout()

    mo.vstack([fig2, pd.DataFrame(filas)])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Conteos semanales: ¿se ajustan a Poisson?

    En un proceso de Poisson puro, la **media** y la **varianza** semanales son iguales ($E[X] = \text{Var}(X) = \lambda$). Elegí una serie después de hacer tu predicción.
    """)
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Antes de ejecutar:** En `fallas_equipos.csv`, ¿en qué equipo esperás que la varianza semanal sea mucho mayor que la media (sobredispersión) y se aparte más de un Poisson puro?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    serie = mo.ui.dropdown(
        ["ENV-1", "ENV-2", "ENV-3", "HOMO-1", "PAST-1", "Mastitis clínica (tambo)"],
        value=None,
        label="Serie semanal (elegí después de predecir)",
    )
    serie
    return (serie,)


@app.cell
def _(fallas, math, mo, np, pd, plt, sanidad, serie):
    mo.stop(serie.value is None, mo.md("Elegí un equipo o la serie de mastitis para comparar lo observado contra Poisson(λ = media)."))
    idx_sem = pd.date_range(fallas["fecha_hora"].min(), fallas["fecha_hora"].max(), freq="W")
    if "Mastitis" in serie.value:
        w = sanidad[sanidad["tipo"] == "mastitis clínica"].set_index("fecha").resample("W").size()
    else:
        w = fallas[fallas["equipo_id"] == serie.value].set_index("fecha_hora").resample("W").size().reindex(idx_sem, fill_value=0)

    lam = float(w.mean())
    var_w = float(w.var(ddof=1))
    ks = np.arange(0, int(w.max()) + 1)
    obs = w.value_counts(normalize=True).reindex(ks, fill_value=0).to_numpy()
    teo = np.array([math.exp(-lam) * (lam ** int(k)) / math.factorial(int(k)) for k in ks])

    fig3, ax3 = plt.subplots(figsize=(8, 3.4))
    ax3.bar(ks - 0.18, obs, width=0.36, color="#3E8E5F", label="Observado")
    ax3.bar(ks + 0.18, teo, width=0.36, color="#E0972E", label=f"Poisson(λ={lam:.2f})")
    ax3.set_title(f"{serie.value}: media = {lam:.3f} · varianza = {var_w:.3f}")
    ax3.set_xlabel("eventos por semana")
    ax3.set_ylabel("proporción")
    ax3.legend()
    fig3.tight_layout()

    razon = var_w / lam if lam > 0 else 0
    mo.vstack([
        fig3,
        mo.md(f"**Media semanal:** {lam:.3f} · **Varianza semanal:** {var_w:.3f} · **Cociente Var/Media:** {razon:.2f}"),
    ])
    return


if __name__ == "__main__":
    app.run()
