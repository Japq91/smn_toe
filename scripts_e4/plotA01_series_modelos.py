#!/usr/bin/env python3
"""plotA01 -- Figura A1 del informe E4: figures/e4/e4_A01_series_modelos.png

Serie anual de la TSM de los 15 modelos en Nino 3.4 y Nino 1+2
(1951-2098, el periodo comun): un punto por modelo y anio, coloreado por
escenario (azul SSP2-4.5, verde SSP3-7.0, rojo SSP5-8.5), y la media de
los 15 modelos de cada escenario en linea continua del mismo color. El
historico (hasta 2014, igual en los tres escenarios) va en gris; ERSSTv5
(1951-2025) en negro. Es la entrada del ajuste polinomial (r02).

Entrada: series_estacionales_*.nc (r01)
Uso: python3 scripts_e4/plotA01_series_modelos.py   (o bash rune4plot.sh A01)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)

COL = {"ssp245": "#1f77b4", "ssp370": "#2ca02c", "ssp585": "#d62728"}   # pedidos para esta figura
COL_HIST = "0.55"
FIN_HIST = 2014


def main():
    s = series()
    y0 = c4.AJUSTE[0]
    tos = s.tos.sel(estacion="anual", anio=slice(y0, FIN), number=SEL)
    obs = s.tos_obs.sel(estacion="anual", anio_obs=slice(y0, c4.OBS_FIN))
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2), layout="constrained", sharex=True)
    for i, var in enumerate(CAJAS):
        ax = axs[i]
        t = tos.sel(variable=var)
        anios = t.anio.values
        hist = anios <= FIN_HIST
        # historico: igual en los tres escenarios, se dibuja una vez
        h = t.sel(escenario=ESCS[0]).values[:, hist]
        ax.scatter(np.tile(anios[hist], h.shape[0]), h.ravel(), s=2, color=COL_HIST, lw=0)
        ax.plot(anios[hist], h.mean(axis=0), color=COL_HIST, lw=1.6)
        for esc in ESCS:
            v = t.sel(escenario=esc).values[:, ~hist]
            ax.scatter(np.tile(anios[~hist], v.shape[0]), v.ravel(), s=2, color=COL[esc], lw=0, alpha=0.6)
            ax.plot(anios[~hist], v.mean(axis=0), color=COL[esc], lw=1.8)
        o = obs.sel(variable=var)
        ax.plot(o.anio_obs, o, color="k", lw=1.0)
        ax.set_xlim(y0, FIN)
        ax.set_xlabel("Año")
        ax.set_ylabel(f"TSM {NOM_VAR[var]} [°C]")
        ax.grid(axis="y", lw=0.4, alpha=0.4)
        p0.titulo_panel(ax, LETRAS[i], NOM_VAR[var])
    h = ([Line2D([], [], color=COL[e], lw=1.8, marker=".", label=NOM_ESC[e]) for e in ESCS] +
         [Line2D([], [], color=COL_HIST, lw=1.6, marker=".", label=f"Histórico ({y0}-{FIN_HIST})"),
          Line2D([], [], color="k", lw=1.0, label="ERSSTv5")])
    fig.legend(handles=h, loc="outside lower center", ncol=5, frameon=False, fontsize=8)
    fig.suptitle(f"TSM anual: puntos = cada uno de los {len(SEL)} modelos; línea = media de los {len(SEL)} modelos")
    guardar(fig, "A01_series_modelos")


if __name__ == "__main__":
    main()
