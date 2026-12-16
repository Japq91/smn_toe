#!/usr/bin/env python3
"""plotA08 -- Figura A8 del informe E4: figures/e4/e4_A08_ruido_interno_eventos.png

Cuanto de la dispersion entre modelos de los cambios del E3 (variabilidad
de 3 meses de las cajas, numero de eventos y de eventos fuertes o mas en
los indices) puede explicarse por la variabilidad interna: varianza
interna (ventanas historicas de 30 anios) / varianza entre modelos del
cambio. Cerca o sobre 1 = el cambio es compatible con el ruido.

Entrada: ruido_enso.csv (r06)
Uso: python3 scripts_e4/plotA08_ruido_interno_eventos.py   (o bash rune4plot.sh A08)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)

METRICAS = {"sigma3m_pct": "Variabilidad de 3 meses (%)", "n_eventos": "Número de eventos",
            "n_fuerte_mas": "Eventos fuertes o más"}


def main():
    r = ruido_enso()
    fig, axs = plt.subplots(1, len(METRICAS), figsize=(12, 3.8), layout="constrained", sharey=True)
    for j, (met, nom) in enumerate(METRICAS.items()):
        ax = axs[j]
        d = ens(r, metrica=met)
        sers = list(dict.fromkeys(d.serie))
        for i, s in enumerate(sers):
            for k, esc in enumerate(ESCS):
                for per, hatch in (("P1", "///"), ("P2", "")):
                    v = ens(d, serie=s, escenario=esc, periodo=per).fraccion_interna
                    if len(v):
                        x = i * 7.5 + k * 2.2 + (0 if per == "P1" else 1)
                        ax.bar(x, v.iloc[0], color=COL_ESC[esc], hatch=hatch, edgecolor="w", width=0.9)
        ax.axhline(1, color="k", lw=0.8, ls="--")
        ax.set_xticks([i * 7.5 + 2.7 for i in range(len(sers))], [NOM_VAR.get(s, s) for s in sers])
        p0.titulo_panel(ax, LETRAS[j], nom)
    axs[0].set_ylabel("Varianza interna / varianza entre modelos")
    leyenda_escenarios(fig, extra=[Patch(facecolor="0.6", hatch="///", edgecolor="w", label=f"P1 ({c3.PERIODOS['P1'][0]}-{c3.PERIODOS['P1'][1]})"),
                                   Patch(facecolor="0.6", label=f"P2 ({c3.PERIODOS['P2'][0]}-{c3.PERIODOS['P2'][1]})")])
    fig.suptitle("Parte de la dispersión entre modelos de los cambios del E3 explicable por variabilidad interna")
    guardar(fig, "A08_ruido_interno_eventos")


if __name__ == "__main__":
    main()
