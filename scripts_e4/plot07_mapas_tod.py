#!/usr/bin/env python3
"""plot07 -- Figura 7 del informe E4: figures/e4/e4_07_mapas_tod.png

Mapas del tiempo de deteccion (ToD) y del anio de emergencia de la TSM
anual, punto por punto de grilla, como la Fig. 4 de Gopika et al. (2024):
(a) mediana del ToD de los 45 pares modelo-escenario, (c) mediana del
anio de emergencia de cada modelo (kappa = 1, ruido de los modelos,
referencia 1951-1980; definicion de este estudio, no el ToE de Gopika) y
(e) ToD de ERSSTv5 con la regresion desde 1951 (datos hasta 2025). El ToD
observado desde 1921 no se muestra aqui (esta en el Cuadro de ToD y en las Figuras A10 y A14).
Achurado negro (///) en (a) y (c): el 80 % o mas de los pares ya detecta /
ya emergio en 2025 (como Gopika, con 2022).
Columna derecha: recuadro de la costa del Peru (como uncert_cmip).

Entrada: mapas_toe_tod.nc (r08)
Uso: python3 scripts_e4/plot07_mapas_tod.py   (o bash rune4plot.sh 07)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)

UMBRAL_ACHURADO = 0.80   # 80 % de los pares, como el acuerdo del IPCC y los informes E2-E3
ACHURADO = "///"

def achurar(ax, da_pares, recuadro=False):
    """Achurado diagonal negro donde >= 80 % de los pares (number x escenario)
    ya ocurrio en 2025."""
    f = (da_pares <= c4.OBS_FIN).mean(["number", "escenario"]).where(oceano())
    f = f.sel(lon=slice(*(PERU["lon"] if recuadro else LON)))
    msk = (f >= UMBRAL_ACHURADO).astype(float).values
    with plt.rc_context({"hatch.color": "k", "hatch.linewidth": 0.5}):
        ax.contourf(f.lon, f.lat, msk, levels=[0.5, 1.5], colors="none",
                    hatches=[ACHURADO], zorder=4)


def main():
    m = mapas()
    td = m.tod_modelo.sel(variable="sst", estacion="anual")
    te = m.toe_m1_modelo.sel(referencia=REF, ruido="modelos", kappa=1, estacion="anual")
    campos = [
        (m.tod_modelo_mediana.sel(variable="sst", estacion="anual"), "ToD, mediana de 45 pares modelo-escenario", td),
        (m.toe_m1_modelo_mediana.sel(referencia=REF, ruido="modelos", kappa=1, estacion="anual"),
         "Año de emergencia de cada modelo (κ = 1), mediana", te),
        (m.tod_obs.sel(variable="sst", estacion="anual"), "ToD, ERSSTv5, regresión desde 1951", None)]
    fig, axs = plt.subplots(len(campos), 2, figsize=(12, 5.4), layout="constrained", sharex="col",
                            gridspec_kw=dict(width_ratios=ANCHOS_PERU))
    niv = niveles_robustos([c[0] for c in campos])
    for i, (da, tit, pares) in enumerate(campos):
        da = da.where(oceano())
        im = mapa_anio(axs[i, 0], da, niv, tit, letra=LETRAS[2 * i])
        mapa_anio(axs[i, 1], da, niv, "      Costa del Perú", letra=LETRAS[2 * i + 1], recuadro=True)
        marcar_no(axs[i, 0], da)
        marcar_no(axs[i, 1], da, recuadro=True)
        if pares is not None:
            achurar(axs[i, 0], pares)
            achurar(axs[i, 1], pares, recuadro=True)
    barra_anio(fig, im, axs, niv, label="Año", shrink=0.95, aspect=35)
    nota_escala(fig, f"Blanco: sin detección hasta {c4.OBS_FIN}. Achurado: ≥ 80 % de los pares ya en {c4.OBS_FIN}. "
                     "Gris: tierra o sin datos.")
    fig.suptitle("Tiempo de detección y año de emergencia de la TSM anual por punto de grilla")
    guardar(fig, "07_mapas_tod")


if __name__ == "__main__":
    main()
