#!/usr/bin/env python3
"""plotA05 -- Figura A5 del informe E4: figures/e4/e4_A05_toe_por_modelo.png

Complemento del TOE (anexo). El TOE del informe es el del conjunto
(Szabo y Szepszo: senal media de los 15 modelos y 3 escenarios frente al
ruido de todos, Figuras 4-5). Aca, como Hawkins y Sutton (2012), la misma
regla se aplica a cada modelo y escenario con su propia senal y su propio
ruido: 45 anios de emergencia, que muestran la dispersion entre modelos y
son los que se comparan con el ToD. (La prueba de la hipotesis del E1,
Nino 1+2 frente a Nino 3.4, esta en el estudio final; ver r07.) TSM anual, kappa = 1, referencia 1985-2014. Cajas entre
los 15 modelos (25-75, mediana, bigotes 10-90) y un punto por modelo.
Columnas = ruido de los modelos y ruido observado.

Entrada: toe_por_modelo.csv (r04)
Uso: python3 scripts_e4/plotA05_toe_por_modelo.py   (o bash rune4plot.sh A05)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)

KAPPA = 1


def main():
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.6), layout="constrained", sharey=True)
    rng = np.random.default_rng(0)
    for j, ruido in enumerate(RUIDOS):
        ax = axs[j]
        for i, var in enumerate(CAJAS):
            for k, esc in enumerate(ESCS):
                x = 1 + 4 * i + k
                d = ens(toe_mod(), referencia=REF, variable=var, estacion="anual", escenario=esc, ruido=ruido,
                        kappa=KAPPA)[c4.TOE_COLUMNA].to_numpy()
                cajas_escenarios(ax, [d], [x], esc, ancho=0.8, fliers=False)
                ax.scatter(x + rng.uniform(-0.18, 0.18, len(d)), censurar(d, 2105), s=10, color="k", zorder=4,
                           lw=0)
        ax.axhline(2025, color="0.6", lw=0.7, ls=":")
        ax.set_xticks([2, 6], [NOM_VAR[v] for v in CAJAS])
        ax.set_xlim(0, 8)
        ax.set_ylim(2000, 2110)
        ax.grid(axis="y", lw=0.4, alpha=0.4)
        p0.titulo_panel(ax, LETRAS[j], NOM_RUIDO[ruido].capitalize())
    axs[0].set_ylabel("TOE (año)")
    leyenda_escenarios(fig, extra=[Line2D([], [], marker="o", ls="", color="k", ms=3, label="un modelo")])
    fig.suptitle(f"Año de emergencia de cada modelo (complemento, Hawkins y Sutton 2012): TSM anual, κ = {KAPPA}, "
                 f"{NOM_REF[REF]}\n(el TOE del informe es el del conjunto; puntos sobre {FIN} = no emerge)", fontsize=11)
    guardar(fig, "A05_toe_por_modelo")


if __name__ == "__main__":
    main()
