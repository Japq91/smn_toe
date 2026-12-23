#!/usr/bin/env python3
"""plotA06 -- Figura A6 del informe E4: figures/e4/e4_A06_ruido_observado.png

Razon entre la varianza del ruido observado (ERSSTv5) y la de los modelos
(residuos del polinomio en 1951-2025), la que reescala V(t) en la prueba
con ruido observado: (a) mapa anual del conjunto; (b) por caja y estacion,
el conjunto (barra) y cada modelo (puntos). Razon > 1: los modelos
subestiman la variabilidad interna.

Entrada: mapas_toe_tod.nc (r08), ruido_obs.csv (r03)
Uso: python3 scripts_e4/plotA06_ruido_observado.py   (o bash rune4plot.sh A06)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)



def main():
    fig = plt.figure(figsize=(12, 6.4), layout="constrained")
    sf = fig.subfigures(2, 1, height_ratios=[0.85, 1.1])
    ax = sf[0].subplots()
    niv = [0.25, 0.33, 0.5, 0.67, 0.8, 0.9, 1.1, 1.25, 1.5, 2, 3, 4]
    cm, norm = p0.discreta("RdBu_r", niv)
    da = mapas().razon_ruido_obs.sel(estacion="anual").sel(lon=slice(*LON))
    im = p0.mapa(ax, da, cm, norm, r"Factor V$_{obs}$/V$_{mod}$, anual (conjunto)", letra="a")
    ejes_geo(ax)
    cb = sf[0].colorbar(im, ax=ax, ticks=niv, extend="both", shrink=0.9, label="Factor")
    cb.ax.tick_params(labelsize=7)
    axs = sf[1].subplots(1, 2, sharey=True)
    r = ruido_obs()
    rng = np.random.default_rng(0)
    for j, var in enumerate(CAJAS):
        a = axs[j]
        for e, est in enumerate(ESTS):
            d = ens(r, variable=var, estacion=est)
            a.bar(e, d[d.number == "conjunto"].razon.iloc[0], color=COL_RUIDO["obs"], alpha=0.6, width=0.6)
            m = d[d.number != "conjunto"].razon
            a.scatter(e + rng.uniform(-0.15, 0.15, len(m)), m, s=8, color="k", lw=0, zorder=3)
        a.axhline(1, color="k", lw=0.8)
        a.set_yscale("log")
        a.set_yticks([0.25, 0.5, 1, 2, 4], ["0.25", "0.5", "1", "2", "4"])
        a.yaxis.set_minor_formatter(plt.NullFormatter())
        a.set_xticks(range(len(ESTS)), [NOM_EST[s] for s in ESTS])
        p0.titulo_panel(a, LETRAS[1 + j], NOM_VAR[var])
    axs[0].set_ylabel(r"Factor V$_{obs}$/V$_{mod}$")
    sf[1].legend(handles=[Patch(color=COL_RUIDO["obs"], alpha=0.6, label="conjunto de 15 modelos"),
                          Line2D([], [], marker="o", ls="", color="k", ms=3, label="cada modelo")],
                 loc="outside lower center", ncol=2, frameon=False, fontsize=8)
    fig.suptitle("Factor de la variabilidad natural observada: varianza de ERSSTv5 / varianza de los modelos (residuos, 1951-2025)")
    guardar(fig, "A06_ruido_observado")


if __name__ == "__main__":
    main()
