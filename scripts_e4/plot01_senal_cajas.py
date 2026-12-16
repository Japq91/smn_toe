#!/usr/bin/env python3
"""plot01 -- Figura 1 del informe E4: figures/e4/e4_01_senal_cajas.png

Senal forzada (Delta T: polinomio de 4.o orden menos su media en la
referencia) de la TSM anual de Nino 3.4 y Nino 1+2: media de los 15
modelos (linea) y percentiles 10-90 (sombra) en cada escenario, con la
anomalia observada de ERSSTv5 (1951-2025) y su polinomio. Columnas = las
dos referencias (1985-2014 y 1951-1980).

Entrada: senal_escenarios.csv (r03), series_estacionales_*.nc (r01),
         senal_residuo_*.nc (r02)
Uso: python3 scripts_e4/plot01_senal_cajas.py   (o bash rune4plot.sh 01)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)


def main():
    sr = nc(f"senal_residuo_{c4.AJUSTE[0]}-{c4.AJUSTE[1]}.nc")
    obs = series().tos_obs.sel(estacion="anual", anio_obs=slice(c4.AJUSTE[0], c4.OBS_FIN))
    fig, axs = plt.subplots(2, 2, figsize=(10, 6.4), layout="constrained", sharex=True, sharey="row")
    for i, var in enumerate(CAJAS):
        for j, ref in enumerate(REFS):
            ax = axs[i, j]
            r0, r1 = c4.REFERENCIAS[ref]
            ax.axvspan(r0, r1 + 1, color="0.92", zorder=0)
            for esc in ESCS:
                d = ens(senal_esc(), referencia=ref, variable=var, estacion="anual", escenario=esc)
                ax.fill_between(d.anio, d.p10, d.p90, color=COL_ESC[esc], alpha=0.2, lw=0)
                ax.plot(d.anio, d.G_esc, color=COL_ESC[esc], lw=1.6, label=NOM_ESC[esc])
            o = obs.sel(variable=var)
            base = float(o.sel(anio_obs=slice(r0, r1)).mean())
            ax.plot(o.anio_obs, o - base, color=COL_OBS, lw=0.6, alpha=0.7, label="ERSSTv5 (anomalía anual)")
            aj = sr.ajuste_obs.sel(variable=var, estacion="anual")
            ax.plot(aj.anio_corto, aj - float(aj.sel(anio_corto=slice(r0, r1)).mean()), color=COL_OBS, lw=1.6,
                    ls="--", label="ERSSTv5 (polinomio 1951-2025)")
            ax.axhline(0, color="0.5", lw=0.6)
            ax.set_xlim(c4.AJUSTE[0], c4.AJUSTE[1])
            if j == 0:
                ax.set_ylabel(f"ΔT {NOM_VAR[var]} [°C]")
            p0.titulo_panel(ax, LETRAS[2 * i + j], f"{NOM_VAR[var]}, {NOM_REF[ref]}")
    axs[1, 0].set_xlabel("Año")
    axs[1, 1].set_xlabel("Año")
    h, l = axs[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="outside lower center", ncol=5, frameon=False, fontsize=8)
    fig.suptitle(f"Señal forzada de la TSM anual: media y p10-p90 de {len(SEL)} modelos (sombra gris: referencia)")
    guardar(fig, "01_senal_cajas")


if __name__ == "__main__":
    main()
