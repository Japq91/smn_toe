#!/usr/bin/env python3
"""plot09 -- Figura 9 del informe E4: figures/e4/e4_09_ilustracion_toe_tod.png

Comparacion de las series del TOE y del ToD, como la Fig. 2 de Gopika
et al. (2024).
  Columna izquierda (TOE, con TODOS los modelos, como el resultado del
    informe): anomalia anual de la TSM respecto de 1985-2014 de los 45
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
    [1921, T] evaluada en T (azul; sombra 10-90 %); en rojo (eje derecho)
    la mediana de la significancia 1 - p de la pendiente (sombra 25-75 %).
    Linea vertical roja: mediana del ToD de los 45 pares (sombra: 10-90 %).
  Fila 3 (como los paneles c y d de Gopika): mapas del TOE del conjunto
    (kappa = 1, ruido de los modelos, ref. 1985-2014) y de la mediana del
    ToD de los 45 pares, con las cajas y la misma escala de anios.
La figura recalcula W y la regresion en [1921, T] de los 45 pares con
common_e4 (lo mismo que r05; el p-valor se lee de tod_pvalores.nc).

Entrada: series_estacionales_*.nc (r01), particion.csv (r03),
         toe_conjunto.csv (r04),
         tod.csv y tod_pvalores.nc (r05), mapas_toe_tod.nc (r08)
Uso: python3 scripts_e4/plot09_ilustracion_toe_tod.py   (o bash rune4plot.sh 09)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)

KAPPA = 1


def main():
    s = series()
    par = particion()
    pv = pvalores()
    r0, r1 = c4.REFERENCIAS[REF]
    fig = plt.figure(figsize=(12, 9.0), layout="constrained")
    sf = fig.subfigures(2, 1, height_ratios=[2.6, 0.75])
    axs = sf[0].subplots(2, 2, sharex="col")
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
                        color="0.82", lw=0, label="anomalía anual, 45 pares (5-95 %)")
        ax.fill_between(p.anio, -ruido, ruido, color="#9ecae1", alpha=0.8, lw=0,
                        label=f"±{KAPPA}·√V(t), ruido de los modelos")
        for sg in (1, -1):
            ax.plot(p.anio, sg * ruido_o, color="#CC79A7", ls=":", lw=1.3,
                    label=f"±{KAPPA}·√V(t), ruido observado" if sg == 1 else None)
        ax.plot(p.anio, p.G, color="k", lw=1.8, label="señal G(t) del conjunto")
        ax.axvline(toe_m, color="#0072B2", lw=1.5, label=f"TOE, ruido de los modelos: {toe_m:.0f}")
        ax.axvline(toe_o, color="#CC79A7", lw=1.5, ls="--", label=f"TOE, ruido observado: {toe_o:.0f}")
        ax.axhline(0, color="0.6", lw=0.5)
        ax.set_ylabel(f"ΔTSM {NOM_VAR[var]} [°C]")
        ax.set_xlim(c4.AJUSTE[0], FIN)
        ax.legend(loc="upper left", fontsize=7, frameon=False)
        p0.titulo_panel(ax, LETRAS[2 * i], f"TOE: {NOM_VAR[var]}, {len(SEL)} modelos × 3 escenarios", fontsize=9)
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
                        color="0.82", lw=0, label="anomalía anual, 45 pares (5-95 %; ref. 1901-1950)")
        ax.fill_between(ts, np.nanpercentile(S_T, 10, axis=0), np.nanpercentile(S_T, 90, axis=0),
                        color="#9ecae1", alpha=0.8, lw=0, label="señal con [1921, T], en T (10-90 %)")
        ax.plot(anios[k], np.median(S_ALL, axis=0), color="k", ls="--", lw=1.4,
                label="señal con todo el período (mediana)")
        ax.plot(ts, np.nanmedian(S_T, axis=0), color="#0072B2", lw=1.8, label="señal con [1921, T], en T (mediana)")
        ax.set_xlim(c4.TOD_INICIO, FIN)
        ax.set_ylabel(f"ΔTSM {NOM_VAR[var]} [°C]")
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
        h, l = ax.get_legend_handles_labels()
        h += [Line2D([], [], color="#D55E00", lw=1.2),
              Line2D([], [], color="#D55E00", lw=1.4)]
        l += ["significancia, mediana y 25-75 % (eje derecho)",
              f"ToD, mediana de 45 pares: {t_med:.0f} (10-90 %, sombra gris: {t10:.0f}-{t90:.0f})"]
        ax2.legend(h, l, loc="lower right", fontsize=7, frameon=True, framealpha=0.9, edgecolor="none")
        p0.titulo_panel(ax, LETRAS[2 * i + 1], f"ToD: {NOM_VAR[var]}, {len(SEL)} modelos × 3 escenarios",
                        fontsize=9)
    for ax in axs[1]:
        ax.set_xlabel("Año")
    # --- mapas (Gopika, Fig. 2c-d): TOE del conjunto y ToD del modelo
    m = mapas()
    am = sf[1].subplots(1, 2)
    toe = m.toe_m1.sel(referencia=REF, ruido="modelos", kappa=KAPPA, estacion="anual")
    tdd = m.tod_modelo_mediana.sel(variable="sst", estacion="anual")
    # misma escala en los dos mapas, para compararlos directamente
    mapa_anio(am[0], rellenar_no_emerge(toe, valido_conjunto()), NIV_TOD,
              f"TOE del conjunto (κ = {KAPPA}, ruido de los modelos)", letra=LETRAS[4])
    im = mapa_anio(am[1], rellenar_no_emerge(tdd), NIV_TOD, "ToD, mediana de 45 pares", letra=LETRAS[5])
    barra_anio(sf[1], im, am, NIV_TOD, label="Año", cada=2, orientation="horizontal", shrink=0.6, aspect=50)
    fig.suptitle("Cómo se obtienen el tiempo de emergencia y el tiempo de detección "
                 "con todos los modelos, como Gopika et al. (2024, Fig. 2)")
    guardar(fig, "09_ilustracion_toe_tod")


if __name__ == "__main__":
    main()
