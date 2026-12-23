#!/usr/bin/env python3
"""plotA14 -- Figura A14 del informe E4: figures/e4/e4_A14_dispersion_toe_tod.png

ToD frente a anio de emergencia, como la Fig. 3a de Gopika et al. (2024):
(a) densidad de todos los puntos de grilla del dominio (30S-30N) y los 45
pares modelo-escenario; (b) las dos cajas, un punto por par. Bajo la
diagonal = se detecta antes de emerger (ToD en el eje y). TSM anual; anio de emergencia de
cada modelo con kappa = 1 y kappa = 2 (Gopika usa 1.6, entre ambos),
ruido de los modelos, referencia 1951-1980. Los pares que no detectan o
no emergen antes de 2098 no entran en (a) y en (b) van al borde.

Entrada: mapas_toe_tod.nc (r08), tod.csv (r05), toe_por_modelo.csv (r04)
Uso: python3 scripts_e4/plotA14_dispersion_toe_tod.py   (o bash rune4plot.sh A14)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)

COL_CAJA = {"nino34": "k", "nino12": "#CC79A7"}
MARC_K = {1: "o", 2: "^"}


def main():
    m = mapas()
    td = m.tod_modelo.sel(variable="sst", estacion="anual")
    te = m.toe_m1_modelo.sel(referencia=REF, ruido="modelos", kappa=1, estacion="anual")
    x, y = te.values.ravel(), td.values.ravel()
    ok = np.isfinite(x) & np.isfinite(y)
    fig, axs = plt.subplots(1, 2, figsize=(11, 6), layout="constrained", sharex=True, sharey=True)
    ax = axs[0]
    hb = ax.hexbin(x[ok], y[ok], gridsize=40, extent=(1990, FIN, 1940, FIN), bins="log", cmap="viridis", mincnt=1)
    # barra dentro del panel (zona sin datos), para que los dos paneles queden juntos e iguales
    cb = fig.colorbar(hb, cax=ax.inset_axes([0.06, 0.36, 0.035, 0.48]), label="Número de casos (punto × par)")
    cb.ax.tick_params(labelsize=8)
    antes = np.mean(y[ok] < x[ok]) * 100
    ax.text(0.03, 0.97, f"ToD antes que el año de emergencia: {antes:.0f} %\n(κ = 1, {ok.sum()} casos con ambos)",
            transform=ax.transAxes, va="top", fontsize=8, bbox=dict(fc="white", ec="0.7", lw=0.5))
    p0.titulo_panel(ax, "a", "Todos los puntos de grilla, κ = 1")
    ax = axs[1]
    for var in CAJAS:
        t = ens(tod(), fuente="modelo", variable=var, estacion="anual").set_index(["number", "escenario"]).tod
        for k in KAPPAS:
            e = ens(toe_mod(), referencia=REF, variable=var, estacion="anual", ruido="modelos", kappa=k)
            e = e.set_index(["number", "escenario"])[c4.TOE_COLUMNA].reindex(t.index)
            ax.scatter(censurar(e.values, FIN + 3), censurar(t.values, FIN + 3), s=18, marker=MARC_K[k],
                       facecolor=COL_CAJA[var] if k == 1 else "none", edgecolor=COL_CAJA[var], lw=0.8,
                       label=f"{NOM_VAR[var]}, κ = {k}")
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    p0.titulo_panel(ax, "b", "Cajas: un punto por par modelo-escenario")
    for ax in axs:
        ax.plot([1940, FIN + 5], [1940, FIN + 5], color="0.4", lw=0.8, ls="--")
        # los dos ejes son años: mismo inicio y final, y la diagonal a 45 grados
        ax.set_xlim(1940, FIN + 5)
        ax.set_ylim(1940, FIN + 5)
        ax.set_aspect("equal")
        ax.set_xlabel("Año de emergencia de cada modelo")
    axs[0].set_ylabel("Tiempo de detección")
    fig.suptitle("ToD frente a año de emergencia, TSM anual (bajo la diagonal: se detecta antes de emerger)")
    guardar(fig, "A14_dispersion_toe_tod")


if __name__ == "__main__":
    main()
