#!/usr/bin/env python3
"""plot05 -- Figura 5 del informe E4: figures/e4/e4_05_mapas_toe.png

Mapa del anio de emergencia (TOE de Szabo y Szepszo) de la TSM anual,
punto por punto de grilla, como Gopika et al. 2024 y con la escala de
uncert_cmip: conjunto de 15 modelos y 3 escenarios, kappa = 1, referencia
1951-1980. Filas = variabilidad natural de los modelos, variabilidad observada y\nsu diferencia (observada - modelos, en anios); columna derecha
= recuadro de la costa del Peru (como los mapas de uncert_cmip).

Entrada: mapas_toe_tod.nc (r08)
Uso: python3 scripts_e4/plot05_mapas_toe.py   (o bash rune4plot.sh 05)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)



NIV_ANIO = np.arange(1992, 2035, 2)   # escala fija de (a)-(d), clases de 2 anios (decision del usuario)
COL_DIF = "RdBu_r"   # azul: emerge antes con la variabilidad observada; rojo: despues


def main():
    m = mapas()
    datos = [m.toe_m1.sel(referencia=REF, ruido=r, kappa=1, estacion="anual").where(oceano()) for r in RUIDOS]
    niv = NIV_ANIO
    dif = (datos[1] - datos[0]).where(oceano())       # variabilidad observada - de los modelos
    centros = np.arange(-10, 11)                     # un anio por color, -10 a +10 (decision del usuario)
    bordes = np.append(centros - 0.5, centros[-1] + 0.5)
    cmap_d = plt.get_cmap(COL_DIF, len(centros) + 2)
    norm_d = mcolors.BoundaryNorm(bordes, cmap_d.N, extend="both")

    fig, axs = plt.subplots(3, 2, figsize=(12, 1.75 * 3 + 1.3), layout="constrained", sharex="col",
                            gridspec_kw=dict(width_ratios=ANCHOS_PERU))
    for i, (ruido, da) in enumerate(zip(RUIDOS, datos)):
        tit = f"{NOM_RUIDO[ruido].capitalize()}, κ = 1, {NOM_REF[REF]}, {NOM_EST['anual']}"
        im = mapa_anio(axs[i, 0], da, niv, tit, letra=LETRAS[2 * i])
        mapa_anio(axs[i, 1], da, niv, "      Costa del Perú", letra=LETRAS[2 * i + 1], recuadro=True)
        marcar_no(axs[i, 0], da)
        marcar_no(axs[i, 1], da, recuadro=True)
    barra_anio(fig, im, axs[:2], niv, label="Año de emergencia", shrink=0.8)

    tit = f"Diferencia ({LETRAS[2]}) − ({LETRAS[0]}): años que adelanta (−) o atrasa (+) la variabilidad observada"
    im_d = mapa_campo(axs[2, 0], dif, cmap_d, norm_d, tit, letra=LETRAS[4])
    mapa_campo(axs[2, 1], dif, cmap_d, norm_d, "      Costa del Perú", letra=LETRAS[5], recuadro=True)
    marcar_no(axs[2, 0], dif)
    marcar_no(axs[2, 1], dif, recuadro=True)
    cb = fig.colorbar(im_d, ax=axs[2], ticks=centros, extend="both", shrink=1.0,
                      label="Diferencia (años)")
    cb.ax.minorticks_off()     # una sola marca por clase, en su centro
    cb.ax.tick_params(labelsize=6.5)

    hay_no = any(bool((d.isnull() & oceano()).any()) for d in datos)
    piso = int(niv_min := min(float(d.min()) for d in datos))
    nota_escala(fig, (f"Blanco en (a)–(d): no emerge antes de {FIN}. " if hay_no else "")
                + f"{piso} es el primer año con V: donde (c) marca {piso}, el adelanto puede ser mayor. "
                "Gris: tierra o sin datos.")
    fig.suptitle(f"TOE de la TSM anual por punto de grilla (conjunto de {len(SEL)} modelos)")
    guardar(fig, "05_mapas_toe")
    v = dif.values[np.isfinite(dif.values)]
    print(f"diferencia: mediana {np.median(v):+.0f} anios, p10-p90 {np.percentile(v, 10):+.0f} a "
          f"{np.percentile(v, 90):+.0f}; antes {100 * (v < 0).mean():.0f} %, igual {100 * (v == 0).mean():.0f} %, "
          f"despues {100 * (v > 0).mean():.0f} %; escala {bordes[0]}..{bordes[-1]}")


if __name__ == "__main__":
    main()
