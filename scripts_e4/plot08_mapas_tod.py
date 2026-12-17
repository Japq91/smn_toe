#!/usr/bin/env python3
"""plot08 -- Figura 8 del informe E4: figures/e4/e4_08_mapas_tod.png

Mapas del tiempo de deteccion (ToD) y del anio de emergencia de la TSM
anual, punto por punto de grilla, como la Fig. 4 de Gopika et al. (2024):
(a) mediana del ToD de los 45 pares modelo-escenario, (b) mediana del
anio de emergencia de cada modelo (kappa = 1, ruido de los modelos,
referencia 1985-2014), (c) ToD de ERSSTv5 con la regresion desde 1921 y
(d) desde 1960 (datos hasta 2025). Puntos negros en (a) y (b): el 75 % o
mas de los pares ya detecta / ya emergio en 2025 (como Gopika, con 2022).
Columna derecha: recuadro de la costa del Peru (como uncert_cmip).

Entrada: mapas_toe_tod.nc (r08)
Uso: python3 scripts_e4/plot08_mapas_tod.py   (o bash rune4plot.sh 08)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)

UMBRAL_PUNTOS = 0.75


def puntos(ax, da_pares, recuadro=False):
    """Punto negro donde >= 75 % de los pares (number x escenario) ya ocurrio en 2025."""
    f = (da_pares <= c4.OBS_FIN).mean(["number", "escenario"]).where(oceano())
    f = f.sel(lon=slice(*(PERU["lon"] if recuadro else LON)))
    yy, xx = np.meshgrid(f.lat, f.lon, indexing="ij")
    msk = (f >= UMBRAL_PUNTOS).values
    ax.scatter(xx[msk], yy[msk], s=1.5 if not recuadro else 4, c="k", lw=0, zorder=4)


def main():
    m = mapas()
    td = m.tod_modelo.sel(variable="sst", estacion="anual")
    te = m.toe_m1_modelo.sel(referencia=REF, ruido="modelos", kappa=1, estacion="anual")
    campos = [
        (m.tod_modelo_mediana.sel(variable="sst", estacion="anual"), "ToD, mediana de 45 pares modelo-escenario", td),
        (m.toe_m1_modelo_mediana.sel(referencia=REF, ruido="modelos", kappa=1, estacion="anual"),
         "Año de emergencia de cada modelo (κ = 1), mediana", te),
        (m.tod_obs.sel(inicio=1921, variable="sst", estacion="anual"), "ToD, ERSSTv5, regresión desde 1921", None),
        (m.tod_obs.sel(inicio=1960, variable="sst", estacion="anual"), "ToD, ERSSTv5, regresión desde 1960", None)]
    fig, axs = plt.subplots(4, 2, figsize=(12, 8.0), layout="constrained", sharex="col",
                            gridspec_kw=dict(width_ratios=ANCHOS_PERU))
    for i, (da, tit, pares) in enumerate(campos):
        da = rellenar_no_emerge(da)
        im = mapa_anio(axs[i, 0], da, NIV_TOD, tit, letra=LETRAS[2 * i])
        mapa_anio(axs[i, 1], da, NIV_TOD, "      Costa del Perú", letra=LETRAS[2 * i + 1], recuadro=True)
        if pares is not None:
            puntos(axs[i, 0], pares)
            puntos(axs[i, 1], pares, recuadro=True)
    barra_anio(fig, im, axs, NIV_TOD, label="Año", cada=2, shrink=0.6)
    nota_escala(fig, f"Triángulo superior: no detectado / no emerge (modelos hasta {FIN}, ERSSTv5 hasta 2025); "
                     f"inferior: antes de 1940. Puntos: ≥ 75 % de los pares ya en {c4.OBS_FIN}. "
                     "Gris: tierra o sin dato en alguno de los modelos.")
    fig.suptitle("Tiempo de detección y año de emergencia de la TSM anual por punto de grilla")
    guardar(fig, "08_mapas_tod")


if __name__ == "__main__":
    main()
