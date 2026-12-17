#!/usr/bin/env python3
"""plotA10 -- Figura A10 del informe E4: figures/e4/e4_A10_tod_obs_inicio.png

Sensibilidad del ToD observado (ERSSTv5, datos hasta 2025) al anio en
que empieza la regresion, de 1890 a 1980, como la Fig. 9 de Gopika et
al. (2024), para el anio y cada trimestre. Lineas verticales: 1921 (el
inicio del metodo) y 1960 (la prueba con datos mas confiables del
Pacifico oriental). Por encima de 2025 = no detectado.

Entrada: tod_obs_inicio.csv (r05)
Uso: python3 scripts_e4/plotA10_tod_obs_inicio.py   (o bash rune4plot.sh A10)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)

COL_EST = {"anual": "k", "DJF": "#0072B2", "MAM": "#009E73", "JJA": "#E69F00", "SON": "#CC79A7"}


def main():
    d = leer("tod_obs_inicio.csv")
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained", sharex=True, sharey=True)
    for j, var in enumerate(CAJAS):
        ax = axs[j]
        for est in ESTS:
            q = ens(d, variable=var, estacion=est).sort_values("inicio")
            y = censurar(q.tod.to_numpy(), c4.OBS_FIN + 3)
            ax.plot(q.inicio, y, marker="o", ms=3, color=COL_EST[est], lw=1.8 if est == "anual" else 1.0,
                    label=NOM_EST[est])
        for x, ls in ((c4.TOD_INICIO, "-"), (c4.TOD_INICIO_OBS_ALT, "--")):
            ax.axvline(x, color="0.5", lw=0.8, ls=ls)
        ax.axhspan(c4.OBS_FIN + 0.5, c4.OBS_FIN + 6, color="0.93", zorder=0)
        ax.text(1891, c4.OBS_FIN + 3, "no detectado", fontsize=7, va="center", color="0.4")
        ax.set_ylim(1940, c4.OBS_FIN + 6)
        ax.set_xlabel("Año de inicio de la regresión")
        p0.titulo_panel(ax, LETRAS[j], f"{NOM_VAR[var]}, ERSSTv5")
    axs[0].set_ylabel("Tiempo de detección")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="outside lower center", ncol=5, frameon=False, fontsize=8)
    fig.suptitle("ToD observado según el año de inicio de la regresión (líneas: 1921 y 1960)")
    guardar(fig, "A10_tod_obs_inicio")


if __name__ == "__main__":
    main()
