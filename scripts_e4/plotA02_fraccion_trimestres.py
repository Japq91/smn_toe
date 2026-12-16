#!/usr/bin/env python3
"""plotA02 -- Figura A2 del informe E4: figures/e4/e4_A02_fraccion_trimestres.png

Como la Figura 3 (fraccion de la incertidumbre en area apilada) para cada
trimestre, referencia 1985-2014. Filas = trimestres, columnas = cajas.

Entrada: particion.csv (r03)
Uso: python3 scripts_e4/plotA02_fraccion_trimestres.py   (o bash rune4plot.sh A02)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)



def main():
    fig, axs = plt.subplots(len(TRIM), 2, figsize=(10, 2.3 * len(TRIM) + 0.8), layout="constrained",
                            sharex=True, sharey=True)
    for i, est in enumerate(TRIM):
        for j, var in enumerate(CAJAS):
            ax = axs[i, j]
            fraccion_apilada(ax, ens(particion(), referencia=REF, variable=var, estacion=est))
            ax.set_ylabel("[%]" if j == 0 else "")
            p0.titulo_panel(ax, LETRAS[2 * i + j], f"{NOM_VAR[var]}, {est}")
    for ax in axs[-1]:
        ax.set_xlabel("Año")
    leyenda_fraccion(fig, ncol=2)
    fig.suptitle(f"Fracción de la incertidumbre de la TSM por trimestre ({NOM_REF[REF]})")
    guardar(fig, "A02_fraccion_trimestres")


if __name__ == "__main__":
    main()
