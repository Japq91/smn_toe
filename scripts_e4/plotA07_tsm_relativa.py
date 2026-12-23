#!/usr/bin/env python3
"""plotA07 -- Figura A7 del informe E4: figures/e4/e4_A07_tsm_relativa.png

Como la Figura 4 (cociente senal/ruido y TOE) para la TSM relativa (caja
menos la media 30S-30N), referencia 1951-1980: el calentamiento propio de
cada caja respecto del tropico, que emerge mucho mas tarde o no emerge.

Entrada: particion.csv (r03), toe_conjunto.csv (r04)
Uso: python3 scripts_e4/plotA07_tsm_relativa.py   (o bash rune4plot.sh A07)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)



def main():
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6), layout="constrained", sharex=True, sharey=True)
    for j, var in enumerate(RELS):
        ax = axs[j]
        d = ens(particion(), referencia=REF, variable=var, estacion="anual").dropna(subset=["V"])
        ax.plot(d.anio, d.GV, color=COL_RUIDO["modelos"], lw=1.6, label="|G|/√V, " + NOM_RUIDO["modelos"])
        ax.plot(d.anio, d.GV_corr, color=COL_RUIDO["obs"], lw=1.6, ls="--", label=r"|G|/√V$_{corr}$, " + NOM_RUIDO["obs"])
        ax.plot(d.anio, d.STN.abs(), color="0.5", lw=1.0, label="|G|/√T")
        for k, ls in zip(KAPPAS, (":", "-.")):
            ax.axhline(k, color="k", lw=0.7, ls=ls)
            for ruido in RUIDOS:
                marcar_toe(ax, toe_valor(REF, var, "anual", ruido, k), k, COL_RUIDO[ruido], abajo=ruido == "modelos")
        ax.set_xlim(d.anio.min(), FIN)
        ax.set_ylim(0, None)
        ax.set_xlabel("Año")
        p0.titulo_panel(ax, LETRAS[j], f"{NOM_VAR[var]}, {NOM_REF[REF]}")
    axs[0].set_ylabel("Señal / variabilidad natural")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="outside lower center", ncol=3, frameon=False, fontsize=8)
    fig.suptitle("Cociente señal/variabilidad natural de la TSM relativa anual (líneas: κ = 1 y 2)")
    guardar(fig, "A07_tsm_relativa")


if __name__ == "__main__":
    main()
