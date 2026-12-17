#!/usr/bin/env python3
"""plot06 -- Figura 6 del informe E4: figures/e4/e4_06_mapas_fracciones.png

Fraccion de la incertidumbre de la TSM anual que aporta cada fuente en
2050 y 2090, punto por punto de grilla (referencia 1985-2014). Columnas =
variabilidad interna, modelo, escenario (los colores de uncert_cmip).

Entrada: mapas_toe_tod.nc (r08)
Uso: python3 scripts_e4/plot06_mapas_fracciones.py   (o bash rune4plot.sh 06)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)

CMAPS = {"fV": "YlOrBr", "fM": "Blues", "fS": "Reds"}
NOMBRES = {"fV": NOM_FUENTE["V"], "fM": NOM_FUENTE["M"], "fS": NOM_FUENTE["S"]}


def main():
    m = mapas()
    anios = m.anio_clave.values.tolist()
    # filas = fuentes, columnas = anios (mapas de toda la franja 30S-30N)
    fig, axs = plt.subplots(len(CMAPS), len(anios), figsize=(12, 1.35 * len(CMAPS) + 0.9), layout="constrained",
                            sharex=True, sharey=True)
    for i, f in enumerate(CMAPS):
        for j, a in enumerate(anios):
            da = m[f].sel(referencia=REF, estacion="anual", anio_clave=a).where(valido_conjunto())
            im, niv = mapa_fraccion(axs[i, j], da, CMAPS[f], f"{NOMBRES[f]}, {a}", letra=LETRAS[len(anios) * i + j])
        cb = fig.colorbar(im, ax=axs[i, :], ticks=niv[::2], shrink=0.9, aspect=12, label="Fracción [%]")
        cb.ax.tick_params(labelsize=8)
    fig.suptitle(f"Fracción de la incertidumbre de la TSM anual ({NOM_REF[REF]})")
    guardar(fig, "06_mapas_fracciones")


if __name__ == "__main__":
    main()
