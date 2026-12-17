#!/usr/bin/env python3
"""plotA09 -- Figura A9 del informe E4: figures/e4/e4_A09_pvalor_tod_obs.png

Valor p de la pendiente de la regresion de la TSM observada (ERSSTv5)
sobre el indice de calentamiento tropical, en funcion del anio final T de
la regresion (desde 1921), para el anio y cada trimestre. El ToD es el
anio desde el cual p queda bajo 0.05 hasta el final de los datos.

Entrada: tod_pvalores.nc (r05)
Uso: python3 scripts_e4/plotA09_pvalor_tod_obs.py   (o bash rune4plot.sh A09)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)

COL_EST = {"anual": "k", "DJF": "#0072B2", "MAM": "#009E73", "JJA": "#E69F00", "SON": "#CC79A7"}


def main():
    p = pvalores().p_obs
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained", sharex=True, sharey=True)
    for j, var in enumerate(CAJAS):
        ax = axs[j]
        for est in ESTS:
            d = p.sel(variable=var, estacion=est)
            ax.plot(d.T_obs, d, color=COL_EST[est], lw=1.8 if est == "anual" else 1.0, label=NOM_EST[est])
        ax.axhline(c4.TOD_ALFA, color="k", lw=0.8, ls="--")
        ax.set_yscale("log")
        ax.set_xlim(int(p.T_obs.min()), int(p.T_obs.max()))
        ax.set_xlabel("Año final de la regresión")
        p0.titulo_panel(ax, LETRAS[j], f"{NOM_VAR[var]}, ERSSTv5")
    axs[0].set_ylabel("Valor p de la pendiente")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="outside lower center", ncol=5, frameon=False, fontsize=8)
    fig.suptitle(f"Detección en ERSSTv5: valor p según el año final (regresión desde {c4.TOD_INICIO}; "
                 f"línea: α = {c4.TOD_ALFA})")
    guardar(fig, "A09_pvalor_tod_obs")


if __name__ == "__main__":
    main()
