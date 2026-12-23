#!/usr/bin/env python3
"""plot08 -- Figura 8 del informe E4: figures/e4/e4_08_ilustracion_toe_tod.png

Comparacion de las series del TOE y del ToD, como la Fig. 2 de Gopika
et al. (2024).
  Columna izquierda (TOE, con TODOS los modelos, como el resultado del
    informe): anomalia anual de la TSM respecto de 1951-1980 de los 45
    pares modelo-escenario (rango 5-95 %, gris), senal G(t) del conjunto
    (negro) y banda +-kappa sqrt(V(t)) del conjunto (sombra, kappa = 1);
    punteado: borde con el ruido observado. Lineas verticales: TOE del
    conjunto con el ruido de los modelos (continua) y con el observado
    (discontinua).
  Columna derecha (ToD, tambien con TODOS los modelos): el ToD es propio
    de cada serie, asi que se calcula en cada uno de los 45 pares y se
    resume con la mediana (como en el informe). Anomalia respecto de
    1901-1950 (gris, 5-95 %), mediana de la senal de la regresion sobre W
    en todo el periodo (negro punteado) y de la senal estimada solo con
    [1951, T] evaluada en T (azul; sombra 10-90 %); en naranja (eje derecho)
    la mediana de la significancia 1 - p de la pendiente (sombra 25-75 %).
    Linea vertical naranja: mediana del ToD de los 45 pares (sombra: 10-90 %).
  Una leyenda por columna, debajo de las series (los paneles de cada columna
  son iguales); el anio de cada linea vertical va escrito junto a ella.
  Fila 3 (como los paneles c y d de Gopika): mapas del TOE del conjunto
    (kappa = 1, ruido de los modelos, ref. 1951-1980) y de la mediana del
    ToD de los 45 pares, con las cajas y la misma escala de anios.
La figura recalcula W y la regresion en [1951, T] de los 45 pares con
common_e4 (lo mismo que r05; el p-valor se lee de tod_pvalores.nc).

Entrada: series_estacionales_*.nc (r01), particion.csv (r03),
         toe_conjunto.csv (r04),
         tod.csv y tod_pvalores.nc (r05), mapas_toe_tod.nc (r08)
Uso: python3 scripts_e4/plot08_ilustracion_toe_tod.py   (o bash rune4plot.sh 08)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)

KAPPA = 1


def anotar_anio(ax, x, color, derecha, y=0.97):
    """Anio de una linea vertical, escrito junto a ella (arriba del panel o en y)."""
    ax.annotate(f"{x:.0f}", xy=(x, y), xycoords=("data", "axes fraction"), color=color, fontsize=8,
                ha="left" if derecha else "right", va="top" if y > 0.5 else "bottom", xytext=(3 if derecha else -3, 0),
                textcoords="offset points", fontweight="bold")


def main():
    s = series()
    par = particion()
    pv = pvalores()
    r0, r1 = c4.REFERENCIAS[REF]
    fig = plt.figure(figsize=(12, 9.0), layout="constrained")
    sf = fig.subfigures(2, 1, height_ratios=[2.6, 0.75])
    axs = sf[0].subplots(2, 2, sharex=True, sharey=True)
    for i, var in enumerate(CAJAS):
        # --- TOE del conjunto (15 modelos x 3 escenarios)
        ax = axs[i, 0]
        x = s.tos.sel(number=SEL, variable=var, estacion="anual", anio=slice(*c4.AJUSTE))
        an = (x - x.sel(anio=slice(r0, r1)).mean("anio")).stack(par=("number", "escenario")).values
        p = ens(par, referencia=REF, variable=var, estacion="anual").sort_values("anio")
        p = p[(p.anio >= c4.AJUSTE[0]) & (p.anio <= FIN)]
        ruido, ruido_o = KAPPA * np.sqrt(p.V), KAPPA * np.sqrt(p.V_corr)
        toe_m = toe_valor(REF, var, "anual", "modelos", KAPPA)
        toe_o = toe_valor(REF, var, "anual", "obs", KAPPA)
        ax.fill_between(x.anio, np.nanpercentile(an, 5, axis=1), np.nanpercentile(an, 95, axis=1),
                        color="0.82", lw=0, label="anomalía anual, 45 pares (5–95 %)")
        ax.fill_between(p.anio, -ruido, ruido, color="#9ecae1", alpha=0.8, lw=0,
                        label="±√V, variabilidad natural de los modelos")
        for sg in (1, -1):
            ax.plot(p.anio, sg * ruido_o, color="#CC79A7", ls=":", lw=1.3,
                    label="±√V$_{corr}$, variabilidad natural observada" if sg == 1 else None)
        ax.plot(p.anio, p.G, color="k", lw=1.8, label="señal G del conjunto")
        ax.axvline(toe_m, color="#0072B2", lw=1.5, label="TOE, variabilidad natural de los modelos")
        ax.axvline(toe_o, color="#CC79A7", lw=1.5, ls="--", label="TOE, variabilidad natural observada")
        anotar_anio(ax, toe_m, "#0072B2", toe_m >= toe_o)
        anotar_anio(ax, toe_o, "#CC79A7", toe_o > toe_m)
        ax.axhline(0, color="0.6", lw=0.5)
        ax.set_ylabel(f"ΔTSM {NOM_VAR[var]} [°C]")
        p0.titulo_panel(ax, LETRAS[2 * i], f"Emergencia (TOE), {NOM_VAR[var]}", fontsize=9)
        # --- ToD con todos los modelos (45 pares): cada serie tiene su ToD; se muestra la mediana
        ax = axs[i, 1]
        anios = s.anio.values
        k = (anios >= c4.TOD_INICIO) & (anios <= FIN)
        ts = pv.T.values
        Y, S_T, S_ALL = [], [], []
        for nn in SEL:
            for esc in c4.ESCENARIOS:
                y = c4.anomalia_base(anios, s.tos.sel(number=nn, escenario=esc, variable=var, estacion="anual").values)
                trop = s.tos.sel(number=nn, escenario=esc, variable="trop30", estacion="anual").values
                w = c4.indice_calentamiento(anios, trop, FIN)
                a_all, b_all = np.polyfit(w[k], y[k], 1)
                s_t = np.full(ts.size, np.nan)
                for j, T in enumerate(ts):
                    kk = k & (anios <= T)
                    a, b = np.polyfit(w[kk], y[kk], 1)
                    s_t[j] = a * w[anios == T][0] + b
                Y.append(y[k]); S_T.append(s_t); S_ALL.append(a_all * w[k] + b_all)
        Y, S_T, S_ALL = np.array(Y), np.array(S_T), np.array(S_ALL)
        t_pares = ens(tod(), fuente="modelo", variable=var, estacion="anual").tod.values
        t_med = float(np.median(censurar(t_pares)))
        t10, t90 = np.percentile(censurar(t_pares), [10, 90], method="nearest")  # como r07
        ax.fill_between(anios[k], np.nanpercentile(Y, 5, axis=0), np.nanpercentile(Y, 95, axis=0),
                        color="0.82", lw=0, label="anomalía anual, 45 pares (5–95 %)")
        ax.fill_between(ts, np.nanpercentile(S_T, 10, axis=0), np.nanpercentile(S_T, 90, axis=0),
                        color="#9ecae1", alpha=0.8, lw=0)
        ax.plot(anios[k], np.median(S_ALL, axis=0), color="k", ls="--", lw=1.4,
                label="señal con todo el período")
        ax.plot(ts, np.nanmedian(S_T, axis=0), color="#0072B2", lw=1.8)
        ax.set_xlim(c4.TOD_INICIO, FIN)
        ax2 = ax.twinx()
        sig = 1 - pv.p.sel(number=SEL, variable=var, estacion="anual").stack(par=("number", "escenario"))
        ax2.fill_between(sig["T"], sig.quantile(0.25, "par"), sig.quantile(0.75, "par"),
                         color="#D55E00", alpha=0.15, lw=0)
        ax2.plot(sig["T"], sig.median("par"), color="#D55E00", lw=1.2)
        ax2.axhline(1 - c4.TOD_ALFA, color="#D55E00", lw=0.7, ls=":")
        ax2.set_ylim(0, 1.02)
        ax2.set_ylabel("Significancia 1 - p", color="#D55E00")
        ax2.tick_params(axis="y", colors="#D55E00")
        ax2.spines["right"].set_visible(True)
        ax.axvspan(t10, t90, color="0.5", alpha=0.08, lw=0)
        ax.axvline(t_med, color="#D55E00", lw=1.4)
        anotar_anio(ax, t_med, "#D55E00", True, y=0.03)
        p0.titulo_panel(ax, LETRAS[2 * i + 1], f"Detección (ToD), {NOM_VAR[var]}", fontsize=9)
    for ax in axs[1]:
        ax.set_xlabel("Año")
    # una leyenda por columna, debajo de las series (los dos paneles de cada columna son iguales)
    from matplotlib.patches import Patch as _P
    h_toe, l_toe = axs[0, 0].get_legend_handles_labels()
    h_tod = [_P(color="0.82"), Line2D([], [], color="k", ls="--", lw=1.4),
             (_P(color="#9ecae1", alpha=0.8), Line2D([], [], color="#0072B2", lw=1.8)),
             (_P(color="#D55E00", alpha=0.15), Line2D([], [], color="#D55E00", lw=1.2)),
             (_P(color="0.5", alpha=0.15), Line2D([], [], color="#D55E00", lw=1.4))]
    l_tod = ["anomalía anual, 45 pares (5–95 %)", "señal con todo el período",
             "señal con [1951, T], en T (mediana; 10–90 %)", "significancia 1 − p (mediana; 25–75 %)",
             "ToD (mediana; sombra 10–90 %)"]
    kw = dict(fontsize=8, frameon=False, ncol=2, columnspacing=1.2, handlelength=2.2)
    axs[1, 0].legend(h_toe, l_toe, loc="upper center", bbox_to_anchor=(0.5, -0.17), **kw)
    axs[1, 1].legend(h_tod, l_tod, loc="upper center", bbox_to_anchor=(0.5, -0.17), **kw)
    # --- mapas (Gopika, Fig. 2c-d): TOE del conjunto y ToD del modelo
    m = mapas()
    am = sf[1].subplots(1, 2, sharex=True, sharey=True)
    toe = m.toe_m1.sel(referencia=REF, ruido="modelos", kappa=KAPPA, estacion="anual")
    tdd = m.tod_modelo_mediana.sel(variable="sst", estacion="anual")
    # misma escala en los dos mapas, para compararlos directamente
    # escala ajustada a los anios presentes (robusta), comun a los dos mapas
    niv = niveles_robustos([toe, tdd])
    for ax, da, tit, k in ((am[0], toe, f"TOE del conjunto (κ = {KAPPA})", 4),
                           (am[1], tdd, "ToD, mediana de 45 pares", 5)):
        da = da.where(oceano())
        im = mapa_anio(ax, da, niv, tit, letra=LETRAS[k])
        marcar_no(ax, da)
    barra_anio(sf[1], im, am, niv, label="Año",
               orientation="horizontal", shrink=0.6, aspect=50)
    fig.suptitle("Emergencia y detección con los 15 modelos y 3 escenarios (como Gopika et al. 2024, Fig. 2)")
    guardar(fig, "08_ilustracion_toe_tod")


if __name__ == "__main__":
    main()
