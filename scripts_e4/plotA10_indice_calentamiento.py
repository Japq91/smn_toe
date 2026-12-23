#!/usr/bin/env python3
"""plotA10 -- Figura A10 del informe E4: figures/e4/e4_A10_indice_calentamiento.png

Calentamiento medio de la banda 30S-30N, como la Fig. 1a de Gopika et
al. (2024): anomalia anual respecto de 1951-1980 (base del ToD, ver
common_e4.TOD_BASE) en ERSSTv5 (verde) con su polinomio de 4.o orden
(rojo), y mediana y percentiles 10-90 de los 15 modelos en cada
escenario. Es la base del indice W(t) sobre el que se regresa la TSM de
cada caja para el ToD.

Entrada: series_estacionales_*.nc (r01)
Uso: python3 scripts_e4/plotA10_indice_calentamiento.py   (o bash rune4plot.sh A10)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)



def main():
    s = series()
    anios = s.anio.values
    m = (anios >= c4.COMUN[0]) & (anios <= FIN)
    tr = s.tos.sel(number=SEL, variable="trop30", estacion="anual")
    fig, ax = plt.subplots(figsize=(10, 4.6), layout="constrained")
    for esc in ESCS:
        a = c4.anomalia_base(anios, tr.sel(escenario=esc).values)
        for tramo, col, lab in (((anios >= c4.TOD_INICIO) & (anios <= 2014), "0.5", "Histórico (mediana, p10-p90)"),
                                ((anios >= 2014) & (anios <= FIN), COL_ESC[esc], f"{NOM_ESC[esc]} (mediana, p10-p90)")):
            if col == "0.5" and esc != ESCS[0]:
                continue   # el historico es igual en los tres escenarios
            x = a[:, tramo]
            ax.fill_between(anios[tramo], np.nanpercentile(x, 10, 0), np.nanpercentile(x, 90, 0), color=col,
                            alpha=0.18, lw=0)
            ax.plot(anios[tramo], np.nanmedian(x, 0), color=col, lw=1.6, label=lab)
    ao = s.anio_obs.values
    o = c4.anomalia_base(ao, s.tos_obs.sel(variable="trop30", estacion="anual").values)
    k = (ao >= c4.TOD_INICIO) & (ao <= c4.OBS_FIN)
    aj = c4.indice_calentamiento(ao, s.tos_obs.sel(variable="trop30", estacion="anual").values, c4.OBS_FIN)[k]
    ax.plot(ao[k], o[k], color="#009E73", lw=1.0, label="ERSSTv5")
    ax.plot(ao[k], aj, color="#B2182B", lw=1.6, ls="--", label="ERSSTv5, W(t): polinomio de 4.º orden desde 1951")
    ax.axhline(0, color="0.6", lw=0.6)
    ax.set_xlim(c4.TOD_INICIO, FIN)
    ax.set_xlabel("Año")
    ax.set_ylabel("Anomalía TSM 30°S-30°N [°C]")
    ax.grid(lw=0.4, alpha=0.4)
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    fig.suptitle(f"Calentamiento medio 30°S-30°N (ref. {c4.TOD_BASE[0]}-{c4.TOD_BASE[1]}), {len(SEL)} modelos y ERSSTv5")
    guardar(fig, "A10_indice_calentamiento")


if __name__ == "__main__":
    main()
