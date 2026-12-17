#!/usr/bin/env python3
"""plot10 -- Figura 10 del informe E4: figures/e4/e4_10_histogramas_toe_tod.png

Distribucion del ToD y del anio de emergencia entre los 45 pares
modelo-escenario, TSM anual, como las Figs. 5c-d y 8b de Gopika et al.
(2024): histograma en clases de 5 anios y, en gris (eje derecho), el
porcentaje acumulado de pares que ya detectan / ya emergieron. Lineas
verticales: ToD de ERSSTv5 (regresion desde 1921 y desde 1960) y TOE del
conjunto (Szabo y Szepszo) con los dos ruidos. Kappa = 1, referencia
1985-2014.

Entrada: tod.csv (r05), toe_por_modelo.csv y toe_conjunto.csv (r04)
Uso: python3 scripts_e4/plot10_histogramas_toe_tod.py   (o bash rune4plot.sh 10)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)

BINS = np.arange(1960, FIN + 6, 5)


def histograma(ax, x, color, izquierda):
    """El eje de conteo va solo en la columna izquierda y el de % en la derecha."""
    x = np.asarray(x, float)
    ax.hist(x[np.isfinite(x)], bins=BINS, color=color, alpha=0.75, edgecolor="w")
    if izquierda:
        ax.set_ylabel("Número de pares modelo-escenario")
    ax2 = ax.twinx()
    anios = np.arange(BINS[0], FIN + 1)
    ax2.plot(anios, [100 * np.mean(np.isfinite(x) & (x <= a)) for a in anios], color="0.4", lw=1.6)
    ax2.set_ylim(0, 102)
    if izquierda:
        ax2.tick_params(labelright=False)
    else:
        ax2.set_ylabel("% acumulado", color="0.4")
    ax2.spines["right"].set_visible(True)
    ne = int(np.sum(~np.isfinite(x)))
    if ne:
        ax.text(0.98, 0.55, f"{ne} de {len(x)}\nsin {('detectar' if color == COL_TOD else 'emerger')}\nantes de {FIN}",
                transform=ax.transAxes, ha="right", fontsize=7)
    return ax2


COL_TOD, COL_TOE = "#D55E00", "#0072B2"


def main():
    fig, axs = plt.subplots(2, 2, figsize=(12, 6.5), layout="constrained", sharex=True, sharey=True)
    for i, var in enumerate(CAJAS):
        ax = axs[i, 0]
        t = ens(tod(), fuente="modelo", variable=var, estacion="anual").tod
        histograma(ax, t, COL_TOD, izquierda=True)
        o = ens(tod(), fuente="obs", variable=var, estacion="anual").iloc[0]
        for col, ls, lab in (("tod", "-", "desde 1921"), ("tod_ini1960", "--", "desde 1960")):
            v = o[col]
            if np.isfinite(v):
                ax.axvline(v, color="k", ls=ls, lw=1.4, label=f"ERSSTv5 {lab}: {v:.0f}")
            else:
                ax.plot([], [], color="k", ls=ls, label=f"ERSSTv5 {lab}: no detectado")
        ax.legend(loc="upper left", fontsize=7, framealpha=0.9, edgecolor="none")
        p0.titulo_panel(ax, LETRAS[2 * i], f"Tiempo de detección, {NOM_VAR[var]}")
        ax = axs[i, 1]
        e = ens(toe_mod(), referencia=REF, variable=var, estacion="anual", ruido="modelos", kappa=1)[c4.TOE_COLUMNA]
        histograma(ax, e, COL_TOE, izquierda=False)
        for r, ls in zip(RUIDOS, ("-", "--")):
            v = toe_valor(REF, var, "anual", r, 1)
            ax.axvline(v, color="k", ls=ls, lw=1.4, label=f"TOE del conjunto, {NOM_RUIDO[r]}: {txt_anio(v)}")
        ax.legend(loc="upper left", fontsize=7, framealpha=0.9, edgecolor="none")
        p0.titulo_panel(ax, LETRAS[2 * i + 1], f"Emergencia por modelo (κ = 1), {NOM_VAR[var]}")
    for ax in axs[1]:
        ax.set_xlabel("Año")
        ax.set_xlim(BINS[0], FIN + 2)
    axs[0, 0].set_ylim(0, 1.25 * axs[0, 0].get_ylim()[1])   # sitio para la leyenda sobre las barras
    fig.suptitle(f"ToD y año de emergencia de los 45 pares modelo-escenario, TSM anual (gris: % acumulado)")
    guardar(fig, "10_histogramas_toe_tod")


if __name__ == "__main__":
    main()
