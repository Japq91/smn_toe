#!/usr/bin/env python3
"""plot04 -- Figura 4 del informe E4: figures/e4/e4_04_cociente_senal_ruido.png

Cociente senal/ruido |G|/sqrt(V) de la TSM anual (lo que el TOE de Szabo y
Szepszo compara con kappa), con el ruido de los modelos (linea continua) y
el ruido observado (punteada); en gris, la senal sobre la incertidumbre
total G/sqrt(T). Lineas horizontales: kappa = 1 y 2; puntos: el TOE (primer
anio sobre kappa). Filas = cajas, columnas = referencias.

Entrada: particion.csv (r03), toe_conjunto.csv (r04)
Uso: python3 scripts_e4/plot04_cociente_senal_ruido.py   (o bash rune4plot.sh 04)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)


def main():
    fig, axs = plt.subplots(2, 2, figsize=(10, 6.2), layout="constrained", sharex=True, sharey=True)
    for i, var in enumerate(CAJAS):
        for j, ref in enumerate(REFS):
            ax = axs[i, j]
            d = ens(particion(), referencia=ref, variable=var, estacion="anual").dropna(subset=["V"])
            ax.plot(d.anio, d.GV, color=COL_RUIDO["modelos"], lw=1.6, label="|G|/√V, " + NOM_RUIDO["modelos"])
            ax.plot(d.anio, d.GV_corr, color=COL_RUIDO["obs"], lw=1.6, ls="--", label="|G|/√V, " + NOM_RUIDO["obs"])
            ax.plot(d.anio, d.STN.abs(), color="0.5", lw=1.0, label="|G|/√T (incertidumbre total)")
            for k, ls in zip(KAPPAS, (":", "-.")):
                ax.axhline(k, color="k", lw=0.7, ls=ls)
                ax.text(d.anio.min() + 1, k, f" κ = {k}", va="bottom", fontsize=7)
                for ruido in RUIDOS:
                    t = toe_valor(ref, var, "anual", ruido, k)
                    marcar_toe(ax, t, k, COL_RUIDO[ruido], abajo=ruido == "modelos")
            ax.set_xlim(d.anio.min(), FIN)
            ax.set_ylim(0, None)
            if j == 0:
                ax.set_ylabel("Señal / ruido")
            p0.titulo_panel(ax, LETRAS[2 * i + j], f"{NOM_VAR[var]}, {NOM_REF[ref]}")
    for ax in axs[1]:
        ax.set_xlabel("Año")
    h, l = axs[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="outside lower center", ncol=3, frameon=False, fontsize=8)
    fig.suptitle("Cociente señal/ruido de la TSM anual y TOE (punto: primer año sobre κ)")
    guardar(fig, "04_cociente_senal_ruido")


if __name__ == "__main__":
    main()
