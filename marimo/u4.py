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
    # Unidad 4 · Probabilidad

    Versión interactiva para experimentar con el teorema de Bayes, los falsos positivos y la verificación por simulación sobre `tambo/sanidad.csv`.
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

    sanidad = leer_csv(BASE + "sanidad.csv", parse_dates=["fecha"])
    return (sanidad,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Simulador interactivo de Bayes

    Mové la prevalencia $P(E)$, la sensibilidad $P(+ \mid E)$ y la especificidad $P(- \mid E^c)$ en un escenario genérico y comprobá que el resultado teórico coincide con simular 10.000 vacas.
    """)
    return


@app.cell
def _(mo):
    prev_s = mo.ui.slider(1, 50, value=5, label="Prevalencia P(E) (%)")
    sens_s = mo.ui.slider(50, 99, value=90, label="Sensibilidad P(+|E) (%)")
    esp_s = mo.ui.slider(50, 99, value=90, label="Especificidad P(−|Eᶜ) (%)")
    mo.hstack([prev_s, sens_s, esp_s])
    return esp_s, prev_s, sens_s


@app.cell
def _(esp_s, mo, np, plt, prev_s, sens_s):
    prev = prev_s.value / 100.0
    sens = sens_s.value / 100.0
    esp = esp_s.value / 100.0
    p_fp = 1.0 - esp

    vp = 1000 * prev * sens
    fn = 1000 * prev * (1.0 - sens)
    fp = 1000 * (1.0 - prev) * p_fp
    vn = 1000 * (1.0 - prev) * esp
    ppv_bayes = vp / (vp + fp)

    rng = np.random.default_rng(42)
    n_sim = 10000
    enf = rng.random(n_sim) < prev
    u = rng.random(n_sim)
    pos = np.where(enf, u < sens, u < p_fp)
    ppv_sim = float(enf[pos].mean()) if pos.any() else 0.0

    fig1, ax1 = plt.subplots(figsize=(7.5, 3.2))
    etiquetas = ["VP\n(enferma y +)", "FP\n(sana y +)", "FN\n(enferma y −)", "VN\n(sana y −)"]
    valores = [vp, fp, fn, vn]
    colores = ["#2F6B47", "#C2412D", "#E0972E", "#9AA0AC"]
    ax1.bar(etiquetas, valores, color=colores)
    ax1.set_ylabel("casos cada 1.000")
    ax1.set_title("Desglose de 1.000 casos con estos parámetros")
    for i, v in enumerate(valores):
        ax1.text(i, v + 12, f"{v:.0f}", ha="center", fontsize=10)
    ax1.set_ylim(0, max(valores) * 1.15)
    fig1.tight_layout()

    mo.vstack([
        fig1,
        mo.md(
            f"**Teorema de Bayes:** $P(E \\mid +) = \\mathbf{{{100 * ppv_bayes:.2f}\\,\\%}}$ · "
            f"**Simulación (10.000 vacas):** {100 * ppv_sim:.2f} %"
        ),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. Datos reales de El Ombú: test CMT vs laboratorio (`sanidad.csv`)

    Antes de revelar el resultado sobre las 1.440 pruebas de El Ombú, pensá tu respuesta.
    """)
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Por qué:** ¿Por qué $P(\\text{enferma} \\mid \\text{CMT}+)$ da mucho menor que la sensibilidad del test?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    btn_cmt = mo.ui.run_button(label="Calcular Bayes sobre sanidad.csv y simular 10.000 vacas")
    btn_cmt
    return (btn_cmt,)


@app.cell
def _(btn_cmt, mo, np, pd, sanidad):
    mo.stop(not btn_cmt.value, mo.md("Tocá el botón cuando hayas pensado tu respuesta para ver la tabla real del CMT y su verificación."))
    cmt = sanidad[sanidad["tipo"] == "test CMT"]
    tabla = pd.crosstab(cmt["resultado_cmt"], cmt["diagnostico_laboratorio"])
    tp = int(tabla.loc["positivo", "positivo"])
    fn = int(tabla.loc["negativo", "positivo"])
    fp = int(tabla.loc["positivo", "negativo"])
    tn = int(tabla.loc["negativo", "negativo"])
    n_tot = tp + fn + fp + tn

    prev_r = (tp + fn) / n_tot
    sens_r = tp / (tp + fn)
    esp_r = tn / (fp + tn)
    ppv_r = (sens_r * prev_r) / (sens_r * prev_r + (1 - esp_r) * (1 - prev_r))

    rng = np.random.default_rng(123)
    enf = rng.random(10000) < prev_r
    u = rng.random(10000)
    pos = np.where(enf, u < sens_r, u < (1 - esp_r))
    ppv_sim_r = float(enf[pos].mean())

    mo.vstack([
        tabla,
        mo.md(f"""
        - **Registros `test CMT`:** {n_tot} (TP={tp}, FP={fp}, FN={fn}, VN={tn})
        - **Prevalencia:** {100 * prev_r:.2f} % · **Sensibilidad:** {100 * sens_r:.2f} % · **Especificidad:** {100 * esp_r:.2f} %
        - **P(enferma | CMT+) por Bayes:** **{100 * ppv_r:.2f} %**
        - **Verificación simulando 10.000 vacas:** {100 * ppv_sim_r:.2f} %
        """),
    ])
    return


if __name__ == "__main__":
    app.run()
