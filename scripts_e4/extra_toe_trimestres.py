#!/usr/bin/env python3
"""extra -- Figura que ya no esta en el informe E4 (sus valores estan en el
Cuadro de TOE por estacion): figures/e4/e4_extra_toe_trimestres.png.
rune4plot.sh no la corre; ni el informe ni la presentacion la usan.

TOE del conjunto (media de los 3 escenarios) como rango entre el ruido de
los modelos y el ruido observado, para el anio y cada trimestre: un
segmento por estacion con un punto en cada extremo (azul = ruido de los
modelos, rosado = ruido observado). Columnas = kappa 1 y 2; filas = cajas.
Referencia 1985-2014 (rellenos) y 1951-1980 (huecos, desplazados).

Entrada: toe_conjunto.csv (r04)
Uso: python3 scripts_e4/extra_toe_trimestres.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)


def main():
    fig, axs = plt.subplots(2, 2, figsize=(10, 6), layout="constrained", sharex=True, sharey=True)
    y = np.arange(len(ESTS))[::-1]
    for i, var in enumerate(CAJAS):
        for j, k in enumerate(KAPPAS):
            ax = axs[i, j]
            for desp, ref in zip((0.13, -0.13), REFS):
                for yy, est in zip(y, ESTS):
                    t = {r: toe_valor(ref, var, est, r, k) for r in RUIDOS}
                    tc = {r: min(censurar(np.array([v]))[0], 2104) for r, v in t.items()}
                    ax.plot([tc["modelos"], tc["obs"]], [yy + desp] * 2, color="0.5", lw=1.2, zorder=1)
                    for r in RUIDOS:
                        hueco = ref != REF
                        ax.plot(tc[r], yy + desp, marker="o", ls="", ms=6, zorder=3,
                                mfc="white" if hueco else COL_RUIDO[r], mec=COL_RUIDO[r], mew=1.2)
                    if ref == REF:
                        ax.text(2106, yy + desp, f"{txt_anio(t['modelos'])} / {txt_anio(t['obs'])}",
                                va="center", fontsize=7)
            ax.axvline(2025, color="0.6", lw=0.7, ls=":")
            ax.set_yticks(y, [NOM_EST[e] for e in ESTS])
            ax.set_xlim(2000, 2125)
            ax.set_xticks(range(2000, 2101, 20))
            ax.grid(axis="x", lw=0.4, alpha=0.4)
            p0.titulo_panel(ax, LETRAS[2 * i + j], f"{NOM_VAR[var]}, κ = {k}")
    for ax in axs[1]:
        ax.set_xlabel("TOE (año)")
    h = [Line2D([], [], marker="o", ls="", color=COL_RUIDO[r], label=NOM_RUIDO[r]) for r in RUIDOS]
    h += [Line2D([], [], marker="o", ls="", color="0.4", label=f"relleno: {NOM_REF[REF]}"),
          Line2D([], [], marker="o", ls="", mfc="white", mec="0.4", label=f"hueco: {NOM_REF[REF_ALT]}")]
    fig.legend(handles=h, loc="outside lower center", ncol=4, frameon=False, fontsize=8)
    fig.suptitle("TOE del conjunto (3 escenarios) por estación; texto: ruido de los modelos / ruido observado "
                 f"({NOM_REF[REF]}); >{FIN} = no emerge", fontsize=10)
    guardar(fig, "extra_toe_trimestres")


if __name__ == "__main__":
    main()
