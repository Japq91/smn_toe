#!/usr/bin/env python3
"""plot02 -- Figura 2 del informe E4: figures/e4/e4_02_pluma_incertidumbre.png

Como la Fig. 2 de Hawkins y Sutton (2011, Clim Dyn 37:407, "The potential
to narrow uncertainty in projections of regional precipitation change";
files_pdf/hawkins2010regional.pdf): la incertidumbre total de la TSM anual
proyectada (Delta T respecto de 1985-2014) alrededor de la senal media del
conjunto G(t), separada en sus tres fuentes, una banda dentro de otra:
variabilidad interna (adentro), modelo y escenario (afuera). Colores de
las fuentes como en la Figura 2 y en uncert_cmip.

Ancho de las bandas (Apendice 2 de Hawkins y Sutton): con desviaciones
I = sqrt(V), M = sqrt(M), S = sqrt(S) y total T = sqrt(V + M + S), las
desviaciones se escalan por un factor comun F = (I + M + S) / T para que
sumen T, y los bordes quedan en G +- z*I/F, G +- z*(I+M)/F y G +- z*T,
con z = 1.645 (intervalo del 90 %). V, M y S son los de particion.csv
(r03), los mismos de la Figura 3.

Diferencias con el original:
  - Hawkins y Sutton usan medias decadales (esa version es la Figura A12,
    plotA12_pluma_decadal.py); aqui V es la variabilidad
    interanual (anual), como en toda la particion de E4, por eso la banda
    interna es mas ancha que en su figura.
  - La pluma de colores empieza en 2015 (inicio de los SSP). Antes, en
    gris, el rango del 90 % (percentiles 5-95) de los 45 ajustes
    polinomiales modelo-escenario, con la media en blanco, como el gris
    "historico" del original.
  - Linea negra punteada: borde de la banda interna si el ruido fuera el
    observado (V_corr, ERSSTv5), igual que la linea punteada de la Figura 3.
  - Negro continuo: ERSSTv5 anual, anomalia respecto de 1985-2014.

Entrada: particion.csv (r03), senal_residuo_1951-2098.nc (r02),
         series_estacionales_*.nc (r01)
Uso: python3 scripts_e4/plot02_pluma_incertidumbre.py   (o bash rune4plot.sh 02)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)
import matplotlib.patheffects as pe  # noqa: E402

Z90 = 1.645
INI_ESC = 2015
COL_HIST = "0.6"
DECADA = 10


def bordes(V, M, S):
    """Semi-anchos (interna, interna+modelo, total) con el escalado de
    Hawkins y Sutton (2011, Apendice 2)."""
    i, m, s = np.sqrt(V), np.sqrt(M), np.sqrt(S)
    t = np.sqrt(V + M + S)
    f = (i + m + s) / t
    return Z90 * i / f, Z90 * (i + m) / f, Z90 * t


def media_decadal(da, dim):
    """Media movil centrada de 10 anios (solo ventanas completas): la
    "media decadal" de Hawkins y Sutton, para cada anio."""
    return da.rolling({dim: DECADA}, center=True, min_periods=DECADA).mean()


def v_decadal(res, res_corto, res_obs):
    """V(t) con medias decadales: el mismo calculo de r03
    (c4.varianza_interna: ventana [t-30, t-1] y media movil de 10 anios)
    sobre los residuos ya promediados en 10 anios. Devuelve V_dec(t) y la
    razon ruido observado / ruido de los modelos tambien con medias
    decadales (residuos de 1951-2025, como en r03)."""
    rd = media_decadal(res, "anio")
    v = c4.varianza_interna(res.anio.values, rd.transpose(..., "anio").values)
    v_obs = float(np.nanvar(media_decadal(res_obs, "anio_corto").values, ddof=c4.DDOF_V))
    v_mod = float(np.nanvar(media_decadal(res_corto, "anio_corto").values, ddof=c4.DDOF_V))
    return pd.Series(v, index=res.anio.values), v_obs / v_mod


def figura(decadal=False, nombre="02_pluma_incertidumbre"):
    ref = REF
    par = particion()
    sr = nc("senal_residuo_1951-2098.nc").sel(number=SEL)
    delta = sr.delta.sel(referencia=ref, estacion="anual")
    s = series()
    r0, r1 = (int(a) for a in ref.split("-"))
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), layout="constrained", sharex=True, sharey=True)
    for k, var in enumerate(CAJAS):
        ax = axs[k]
        d = ens(par, referencia=ref, variable=var, estacion="anual").sort_values("anio")
        # historico: rango 5-95 % de los 45 ajustes modelo-escenario
        h = delta.sel(variable=var, anio=slice(None, INI_ESC)).stack(par=("number", "escenario")).values
        anios_h = delta.anio.sel(anio=slice(None, INI_ESC)).values
        ax.fill_between(anios_h, np.percentile(h, 5, axis=1), np.percentile(h, 95, axis=1),
                        color=COL_HIST, lw=0)
        ax.plot(anios_h, h.mean(axis=1), color="w", lw=1.6)
        # pluma de las tres fuentes desde 2015
        p = d[(d.anio >= INI_ESC) & (d.anio <= FIN)].dropna(subset=["T"]).copy()
        if decadal:
            q = dict(variable=var, estacion="anual")
            vd, razon = v_decadal(sr.residuo.sel(**q), sr.residuo_corto.sel(**q), sr.residuo_obs.sel(**q))
            p["V"] = vd.reindex(p.anio).to_numpy()
            p["V_corr"] = p.V * razon
            print(f"  {var}: V anual / V decadal en {FIN} = "
                  f"{float(d.set_index('anio').V[FIN]):.3f} / {p.V.iloc[-1]:.3f}; razon obs/mod decadal = {razon:.2f}")
        x, g = p.anio.to_numpy(), p.G.to_numpy()
        bi, bm, bt = bordes(p.V.to_numpy(), p.M.to_numpy(), p.S.to_numpy())
        for lo, hi, f in ((bm, bt, "S"), (bi, bm, "M")):
            ax.fill_between(x, g + lo, g + hi, color=COL_FUENTE[f], lw=0)
            ax.fill_between(x, g - hi, g - lo, color=COL_FUENTE[f], lw=0)
        ax.fill_between(x, g - bi, g + bi, color=COL_FUENTE["V"], lw=0)
        ax.plot(x, g, color="w", lw=1.6)
        bi_c, _, _ = bordes(p.V_corr.to_numpy(), p.M.to_numpy(), p.S.to_numpy())
        for sg in (1, -1):
            ax.plot(x, g + sg * bi_c, color="k", ls=":", lw=1.1)
        # ERSSTv5, anomalia respecto de la referencia (anual o media decadal centrada)
        o = s.tos_obs.sel(variable=var, estacion="anual", anio_obs=slice(c4.AJUSTE[0], c4.OBS_FIN))
        o = o - o.sel(anio_obs=slice(r0, r1)).mean()
        if decadal:
            ax.plot(o.anio_obs, o, color="0.35", lw=0.6)
            o = media_decadal(o, "anio_obs")
            ax.plot(o.anio_obs, o, color="k", lw=1.6)
        else:
            ax.plot(o.anio_obs, o, color="k", lw=1.0)
        ax.axhline(0, color="k", lw=0.4)
        ax.set_xlim(c4.AJUSTE[0], FIN)
        ax.set_xlabel("Año")
        ax.grid(lw=0.4, alpha=0.4)
        p0.titulo_panel(ax, LETRAS[k], NOM_VAR[var])
    axs[0].set_ylabel(f"ΔT [°C] (respecto de {ref})")
    hnd = [Patch(color=COL_FUENTE[f], label=NOM_FUENTE[f]) for f in "VMS"]
    hnd += [Patch(color=COL_HIST, label=f"Ajustes 1951-{INI_ESC} (5-95 %)"),
            Line2D([], [], color="w", lw=1.6, label="Media del conjunto",
                   path_effects=[pe.Stroke(linewidth=3, foreground="0.3"), pe.Normal()]),
            Line2D([], [], color="k", ls=":", lw=1.1, label="Variabilidad interna con ruido observado"),
            Line2D([], [], color="k", lw=1.0, label="ERSSTv5")]
    if decadal:
        hnd[-1] = Line2D([], [], color="k", lw=1.6, label="ERSSTv5, media de 10 años")
        hnd.append(Line2D([], [], color="0.35", lw=0.6, label="ERSSTv5 anual"))
    fig.legend(handles=hnd, loc="outside lower center", ncol=4 if not decadal else 5, frameon=False, fontsize=8)
    tipo = "variabilidad interna de medias de 10 años" if decadal else "TSM anual"
    fig.suptitle(f"Incertidumbre total (90 %) y sus fuentes, {tipo} ({len(SEL)} modelos, 3 escenarios)")
    guardar(fig, nombre)


def main():
    figura()


if __name__ == "__main__":
    main()
