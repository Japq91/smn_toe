#!/usr/bin/env python3
"""plotA14 -- Figura A14 del informe E4: figures/e4/e4_A14_tod_trimestres.png

Tiempo de deteccion (ToD, Gopika et al. 2024) de la TSM de Nino 3.4 y
Nino 1+2 en cada estacion, con TODOS los modelos y escenarios, como el
TOE del conjunto: el ToD es propio de cada serie, asi que se calcula en
cada uno de los 45 pares modelo-escenario (regresion sobre el indice de
calentamiento tropical hasta 2098) y se resume en una sola caja por
estacion (p25-p75, bigotes p10-p90, mediana con su valor; puntos: los
pares fuera de p10-p90). Junto a ella: ToD de ERSSTv5 (datos hasta 2025;
regresion desde 1921 y desde 1960) y el TOE del conjunto (Szabo y
Szepszo; kappa = 1, referencia 1985-2014) con el ruido de los modelos y
con el observado.

Entrada: tod.csv (r05), toe_conjunto.csv (r04)
Uso: python3 scripts_e4/plotA14_tod_trimestres.py   (o bash rune4plot.sh A14)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)

MARC_OBS = {"tod": ("*", "ERSSTv5, regresión desde 1921"), "tod_ini1960": ("D", "ERSSTv5, regresión desde 1960")}
COL_CAJA = "#56B4E9"
TOE_ESTILO = {"modelos": dict(color="#0072B2", ls="--", label="TOE del conjunto, ruido de los modelos"),
              "obs": dict(color="#CC79A7", ls=":", label="TOE del conjunto, ruido observado")}


def main():
    fig, axs = plt.subplots(2, 1, figsize=(10, 7), layout="constrained", sharex=True, sharey=True)
    t = tod()
    for i, var in enumerate(CAJAS):
        ax = axs[i]
        for e, est in enumerate(ESTS):
            x0 = 2 * e
            d = censurar(ens(t, fuente="modelo", variable=var, estacion=est).tod.to_numpy(float))
            ax.boxplot([d], positions=[x0], widths=0.55, whis=(10, 90), patch_artist=True, manage_ticks=False,
                       showfliers=True, boxprops=dict(facecolor=COL_CAJA, edgecolor="#0072B2", lw=0.8, alpha=0.85),
                       whiskerprops=dict(color="#0072B2"), capprops=dict(color="#0072B2"),
                       medianprops=dict(color="k", lw=1.6),
                       flierprops=dict(marker="o", ms=2.5, mfc="#0072B2", mec="none"))
            med = float(np.percentile(d, 50, method="nearest"))
            ax.text(x0 - 0.33, med, txt_anio(med), ha="right", va="center", fontsize=7.5)
            for ruido, st in TOE_ESTILO.items():
                v = censurar(np.array([toe_valor(REF, var, est, ruido, 1)]))[0]
                ax.hlines(v, x0 - 0.45, x0 + 0.95, color=st["color"], ls=st["ls"], lw=1.5, zorder=5)
            o = ens(t, fuente="obs", variable=var, estacion=est)
            for col, (mk, _) in MARC_OBS.items():
                v = float(o[col].iloc[0]) if len(o) else np.nan
                xo = x0 + (0.55 if col == "tod" else 0.8)
                if np.isfinite(v):
                    ax.plot(xo, v, marker=mk, color="k", ms=8 if mk == "*" else 5, ls="", zorder=6)
                else:
                    ax.plot(xo, 2031, marker=mk, mfc="white", mec="k", ms=8 if mk == "*" else 5, ls="", zorder=6)
        ax.axhspan(2026, 2036, color="0.95", zorder=0)
        ax.text(-0.95, 2031, "no detectado\nen ERSSTv5", fontsize=6, va="center", color="0.4")
        ax.axhline(2025, color="0.6", lw=0.7, ls=":")
        ax.set_xticks([2 * e + 0.2 for e in range(len(ESTS))], [NOM_EST[s] for s in ESTS])
        ax.set_xlim(-1, 2 * len(ESTS) - 0.8)
        ax.set_ylim(1960, 2105)
        ax.set_ylabel("Año")
        ax.grid(axis="y", lw=0.4, alpha=0.4)
        p0.titulo_panel(ax, LETRAS[i], NOM_VAR[var])
    h = [Patch(facecolor=COL_CAJA, edgecolor="#0072B2", label=f"ToD, {len(SEL)} modelos × 3 escenarios")]
    h += [Line2D([], [], marker=mk, ls="", color="k", label=lab) for mk, lab in MARC_OBS.values()]
    h += [Line2D([], [], marker="*", ls="", mfc="white", mec="k", ms=8,
                 label=f"Símbolo hueco en la franja gris: sin detección con datos hasta {c4.OBS_FIN}")]
    h += [Line2D([], [], color=st["color"], ls=st["ls"], lw=1.5, label=st["label"] + " (κ = 1)")
          for st in TOE_ESTILO.values()]
    fig.legend(handles=h, loc="outside lower center", ncol=3, frameon=False, fontsize=8)
    fig.suptitle(f"Tiempo de detección de la TSM con todos los modelos y escenarios "
                 f"(cajas: {len(SEL) * len(ESCS)} pares; sobre {FIN} = no detectado)")
    guardar(fig, "A14_tod_trimestres")


if __name__ == "__main__":
    main()
