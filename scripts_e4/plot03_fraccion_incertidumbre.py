#!/usr/bin/env python3
"""plot03 -- Figura 3 del informe E4: figures/e4/e4_03_fraccion_incertidumbre.png

Fraccion de la varianza total de la TSM anual proyectada que aporta cada
fuente (modelo, escenario, variabilidad interna), en area apilada como
02_grafica.py de uncert_cmip. Linea punteada: borde de la variabilidad
interna si su nivel es el observado (V_corr). Columnas = cajas;
referencia 1951-1980.

Eje x desde 1990: la fraccion necesita V(t), que es la varianza de los
residuos en los 30 anios previos (la primera ventana completa es
1951-1980) suavizada con una media movil de 10 anios hacia atras, asi que
el primer V es de 1990 (1951 + 30 + 10 - 1). M y S existen desde 1951,
pero sin V no hay total. La fraccion de modelo no es cero en 1990, porque
los modelos ya se separaron respecto de la referencia 1951-1980.

Entrada: particion.csv (r03)
Uso: python3 scripts_e4/plot03_fraccion_incertidumbre.py   (o bash rune4plot.sh 03)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)


def main():
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.7), layout="constrained", sharex=True, sharey=True)
    for j, var in enumerate(CAJAS):
        ax = axs[j]
        fraccion_apilada(ax, ens(particion(), referencia=REF, variable=var, estacion="anual"))
        if j:
            ax.set_ylabel("")
        ax.set_xlabel("Año")
        p0.titulo_panel(ax, LETRAS[j], f"{NOM_VAR[var]}, {NOM_REF[REF]}")
    leyenda_fraccion(fig, ncol=2)
    fig.suptitle(f"Fracción de la incertidumbre de la TSM anual ({len(SEL)} modelos, 3 escenarios)")
    guardar(fig, "03_fraccion_incertidumbre")


if __name__ == "__main__":
    main()
