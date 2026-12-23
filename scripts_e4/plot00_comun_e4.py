#!/usr/bin/env python3
"""plot00_comun_e4 -- configuracion, cargas y funciones de dibujo comunes a
los scripts de figuras del Entregable 4 (scripts_e4/plot<codigo>_<nombre>.py).

No es una figura: lo importan los plot<codigo>_*.py.

Nomenclatura (como E3): el codigo es el numero de la figura en el informe:
  - cuerpo:  01..09   -> figures/e4/e4_01_senal_cajas.png (Figura 1)
  - anexo:   A01..A13 -> figures/e4/e4_A01_series_modelos.png (Figura A1)
Si se agrega, quita o reordena una figura del informe, se renombran script
y figura para que el codigo siga siendo el numero de la figura.

Estilo tomado de uncert_cmip (github.com/Japq91/uncert_cmip, 02_grafica.py
y 03_series_modelos.py), el proyecto del equipo para el TOE por grilla:
  - mapas del anio de emergencia con la escala discreta 'turbo', abierta en
    los dos extremos (triangulo inferior = ya emergio antes del primer
    limite; superior = no emerge antes del fin del periodo comun, 2098), y un recuadro de la costa
    del Peru como sus mapas (ax.set_xlim(-83, -67), set_ylim(-19, 0.5)), con
    3 grados mas al oeste para que la caja Nino 1+2 no quede en el borde;
  - mapas de toda la franja 30S-30N (0-360), como los de Gopika et al. (2024);
  - fraccion de incertidumbre como area apilada en %, con sus colores y su
    orden (modelo azul, escenario rojo, variabilidad interna amarillo);
  - series de cada modelo con un color fijo por modelo (tab20), el mismo
    eje y en todos los escenarios y la leyenda a la derecha.
El resto (mapas con la tierra del shp, letras de panel, escenarios en
colores Okabe-Ito) viene de los helpers de E2 y E3 para que las figuras
de los cuatro informes se vean iguales.

Solo lee data/processed/e4/ (salidas de r01-r08, ./rune4.sh).
"""
import sys
import warnings
from functools import cache
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import matplotlib.patheffects as pe
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts_e4"))
import common_e4 as c4                      # noqa: E402  constantes del metodo
sys.path.insert(0, str(ROOT / "scripts_e2"))
import plot00_comun as p0                   # noqa: E402  mapas, barras, letras (fuerza Agg y la fuente serif)

warnings.filterwarnings("ignore", category=RuntimeWarning)

E4 = c4.E4_DIR
OUT_FIG = ROOT / "figures/e4"
OUT_FIG.mkdir(parents=True, exist_ok=True)

GRUPO = c4.GRUPO
SEL = c4.modelos_grupo()
REF = c4.REF_PRINCIPAL                       # 1951-1980, la unica referencia
ESCS = list(c4.ESCENARIOS)
ESTS = list(c4.ESTACIONES)                    # anual, DJF, MAM, JJA, SON
TRIM = ESTS[1:]
CAJAS = ["nino34", "nino12"]
RELS = ["rel34", "rel12"]
KAPPAS = list(c4.KAPPAS)
RUIDOS = ["modelos", "obs"]
LETRAS = p0.LETRAS
c3 = c4.c3                                    # periodos P1 y P2 del E3
LON = (0, 360)                                # toda la franja 30S-30N, como Gopika et al. (2024)
PERU = dict(lon=(267, 292), lat=(-20, 2))     # recuadro de la costa (uncert_cmip: -83..-67, -19..0.5; +3 grados al oeste)
# Ancho de un mapa de la franja frente al del recuadro del Peru, para que
# tengan la misma altura (360 x 60 grados frente a 25 x 22)
ANCHOS_PERU = [(LON[1] - LON[0]) / 60, (PERU["lon"][1] - PERU["lon"][0]) / (PERU["lat"][1] - PERU["lat"][0])]

NOM_ESC = {"historical": "Histórico", "ssp245": "SSP2-4.5", "ssp370": "SSP3-7.0", "ssp585": "SSP5-8.5",
           "todos": "3 escenarios"}
NOM_VAR = {"nino34": "Niño 3.4", "nino12": "Niño 1+2", "rel34": "Niño 3.4 relativa",
           "rel12": "Niño 1+2 relativa", "sst": "TSM", "rsst": "TSM relativa"}
NOM_EST = {"anual": "anual", "DJF": "DJF", "MAM": "MAM", "JJA": "JJA", "SON": "SON"}
NOM_RUIDO = {"modelos": "variabilidad natural de los modelos", "obs": "variabilidad natural observada"}
NOM_RUIDO_CORTO = {"modelos": "variabilidad de los modelos", "obs": "variabilidad observada"}
NOM_REF = {REF: f"ref. {REF}"}

# Colores: escenarios como E3 (Okabe-Ito); fuentes de incertidumbre como uncert_cmip
COL_ESC = {"historical": "#4D4D4D", "ssp245": "#E69F00", "ssp370": "#D55E00", "ssp585": "#B2182B",
           "todos": "#000000"}
COL_FUENTE = {"M": "#1a4a8c", "S": "#fb0b26", "V": "#fbd326"}
NOM_FUENTE = {"M": "Incertidumbre de modelo", "S": "Incertidumbre de escenario", "V": "Variabilidad interna"}
COL_RUIDO = {"modelos": "#0072B2", "obs": "#CC79A7"}
COL_OBS = "k"

# Escala del anio de emergencia (como uncert_cmip: discreta, turbo, abierta en los dos extremos)
FIN = c4.AJUSTE[1]                            # ultimo anio del periodo comun (2098)
NIV_TOE = np.arange(1995, 2101, 5)   # inferior: antes de 1995 (el primer V es de 1990: 1990 = '1990 o antes')
NIV_TOD = np.arange(1940, 2101, 5)
NO_EMERGE = 2200.0                             # valor que va al triangulo superior (no emerge)

plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "hatch.linewidth": 0.4})


DPI = 150


def guardar(fig, nom):
    """Guarda en figures/e4/e4_<nom>.png y cierra la figura.

    Todas a DPI (150) y con el ancho exacto de figsize, entre 10 y 12 pulgadas;
    solo el alto se recorta o se extiende al contenido (p. ej. la nota al pie)."""
    from matplotlib.transforms import Bbox
    ancho = fig.get_figwidth()
    if not 10 <= ancho <= 12:
        raise ValueError(f"{nom}: ancho {ancho} in; debe estar entre 10 y 12")
    out = OUT_FIG / f"e4_{nom}.png"
    fig.canvas.draw()
    b = fig.get_tightbbox()
    if b.x0 < -0.01 or b.x1 > ancho + 0.01:
        print(f"AVISO {nom}: contenido fuera del ancho ({b.x0:.2f}..{b.x1:.2f} in)", file=sys.stderr)
    fig.savefig(out, dpi=DPI, bbox_inches=Bbox([[0, b.y0 - 0.08], [ancho, b.y1 + 0.08]]))
    plt.close(fig)
    print(f"Listo: {out.relative_to(ROOT)}", file=sys.stderr)


# ---------------------------------------------------------------------
# Cargas (con cache: cada script lee solo lo que usa)
# ---------------------------------------------------------------------

@cache
def leer(nombre):
    path = E4 / nombre
    if not path.exists():
        sys.exit(f"Falta {path}. Correr antes ./rune4.sh.")
    return pd.read_csv(path, dtype={"number": str})


@cache
def nc(nombre):
    path = E4 / nombre
    if not path.exists():
        sys.exit(f"Falta {path}. Correr antes ./rune4.sh.")
    return xr.open_dataset(path)


def particion():   return leer("particion.csv")
def senal_esc():   return leer("senal_escenarios.csv")
def ruido_obs():   return leer("ruido_obs.csv")
def toe_conj():    return leer("toe_conjunto.csv")
def toe_mod():     return leer("toe_por_modelo.csv")
def tod():         return leer("tod.csv")
def hipotesis():   return leer("hipotesis_nino12_nino34.csv")
def ruido_enso():  return leer("ruido_enso.csv")
def series():      return nc(f"series_estacionales_{c4.SERIE[0]}-{c4.SERIE[1]}.nc")
def mapas():       return nc("mapas_toe_tod.nc")
def pvalores():    return nc("tod_pvalores.nc")


def ens(df, **filtro):
    """Filas de df con columna == valor para cada filtro."""
    m = np.ones(len(df), bool)
    for k, v in filtro.items():
        m &= (df[k] == v).to_numpy()
    return df[m]


def toe_valor(ref, var, est, ruido, kappa, esc="todos", col=c4.TOE_COLUMNA):
    r = ens(toe_conj(), referencia=ref, variable=var, estacion=est, escenario=esc, ruido=ruido, kappa=kappa)
    return float(r[col].iloc[0]) if len(r) else np.nan


def censurar(x, valor=NO_EMERGE):
    """NaN (no emerge / no detectado) -> valor > FIN, para cajas y medianas."""
    return np.where(np.isfinite(x), x, valor)


def txt_anio(x):
    return f"{x:.0f}" if np.isfinite(x) and x <= FIN else f">{FIN}"


# ---------------------------------------------------------------------
# Mapas
# ---------------------------------------------------------------------

def oceano():
    """Puntos calculados en r08: los 15 modelos y ERSSTv5 tienen mar."""
    return mapas().razon_ruido_obs.sel(estacion="anual").notnull()


def valido_conjunto():
    return oceano()


def rellenar_no_emerge(da, valido=None):
    """NaN en el mar valido = no emerge antes de FIN -> triangulo superior."""
    valido = oceano() if valido is None else valido
    return da.where(~(valido & da.isnull()), NO_EMERGE).where(valido)


@cache
def peru_borde():
    import geopandas as gpd
    from shapely.affinity import translate
    g = gpd.read_file(p0.SHP_TIERRA)
    geom = g[g.COUNTRY == "Peru"].geometry.iloc[0]
    return gpd.GeoSeries([translate(geom, xoff=360)], crs=g.crs)


def _lon_txt(x, _=None):
    x = (x + 180) % 360 - 180
    if abs(x) < 1e-6 or abs(abs(x) - 180) < 1e-6:
        return f"{abs(x):.0f}°"
    return f"{abs(x):.0f}°{'E' if x > 0 else 'W'}"


def _lat_txt(y, _=None):
    return "0°" if abs(y) < 1e-6 else f"{abs(y):.0f}°{'N' if y > 0 else 'S'}"


def ejes_geo(ax, recuadro=False):
    """Ejes en grados como Gopika et al. (2024): 0°, 100°E, 160°W, 60°W y
    30°S-30°N en la franja; cada 5 grados en el recuadro del Peru."""
    from matplotlib.ticker import FuncFormatter
    if recuadro:
        ax.set_xticks([270, 280, 290])
        ax.set_yticks([-20, -10, 0])
    else:
        ax.set_xticks([0, 100, 200, 300])
        ax.set_yticks([-30, -10, 10, 30])
        ax.set_xlim(LON[0] - 1, LON[1] - 1)
        ax.set_ylim(-31, 31)
    ax.xaxis.set_major_formatter(FuncFormatter(_lon_txt))
    ax.yaxis.set_major_formatter(FuncFormatter(_lat_txt))
    ax.tick_params(labelsize=8)


def mapa_anio(ax, da, niveles, titulo=None, letra=None, recuadro=False, cajas=True):
    """Mapa de un anio (TOE o ToD) con la escala discreta de uncert_cmip."""
    cmap = plt.get_cmap("turbo", len(niveles) + 1)
    norm = mcolors.BoundaryNorm(niveles, cmap.N, extend="both")
    return mapa_campo(ax, da, cmap, norm, titulo, letra, recuadro, cajas)


def mapa_campo(ax, da, cmap, norm, titulo=None, letra=None, recuadro=False, cajas=True):
    """Mapa de la franja tropical (o, con recuadro=True, de la costa del
    Peru) con cualquier escala."""
    if recuadro:
        da = da.sel(lon=slice(*PERU["lon"]))
        da = da.sel(lat=slice(*PERU["lat"])) if da.lat[0] < da.lat[-1] else da.sel(lat=slice(*PERU["lat"][::-1]))
    else:
        da = da.sel(lon=slice(*LON))
    im = p0.mapa(ax, da, cmap, norm, titulo, cajas=cajas, letra=letra)
    if recuadro:
        peru_borde().plot(ax=ax, fc="none", edgecolor="k", linewidth=0.8, zorder=3, aspect=None)
        ax.set_xlim(*PERU["lon"])
        ax.set_ylim(*PERU["lat"])
    ejes_geo(ax, recuadro)
    return im


COL_NO = "white"              # mapas con escala robusta: sin deteccion / sin emergencia


N_MIN_NIVELES = 11
PASOS_ROBUSTOS = (5, 4, 2, 1)   # anios por clase, en orden de preferencia


def niveles_robustos(campos, q=(2, 98)):
    """Escala ajustada a los anios presentes, como robust=True de xarray:
    del percentil 2 al 98 de todos los paneles (solo mar, sin los NaN de
    'no emerge / no detectado'), con bordes en anios enteros multiplos del
    paso. El paso es el mayor de 5, 4, 2 o 1 anios que da al menos
    N_MIN_NIVELES niveles; si ni con 1 anio se llega, queda en 1."""
    v = np.concatenate([da.where(oceano()).values.ravel() for da in campos])
    v = v[np.isfinite(v) & (v < NO_EMERGE)]
    lo, hi = np.percentile(v, q)
    for paso in PASOS_ROBUSTOS:
        niv = np.arange(paso * np.floor(lo / paso), paso * np.ceil(hi / paso) + 1, paso).astype(int)
        if len(niv) >= N_MIN_NIVELES:
            break
    return niv


def paso_txt(niv):
    p = int(niv[1] - niv[0])
    return "1 año" if p == 1 else f"{p} años"


def marcar_no(ax, da, recuadro=False):
    """Puntos de mar sin emergencia / sin deteccion (NaN), en blanco, debajo
    de las cajas y del achurado. Conserva los limites del eje."""
    xl, yl = ax.get_xlim(), ax.get_ylim()
    no = xr.where(oceano() & da.isnull(), 1.0, np.nan)
    if bool(no.notnull().any()):
        no = no.sel(lon=slice(*(PERU["lon"] if recuadro else LON)))
        no.plot(ax=ax, cmap=mcolors.ListedColormap([COL_NO]), add_colorbar=False, add_labels=False, zorder=1)
    ax.set_xlim(xl)
    ax.set_ylim(yl)
    ax.set_xlabel(""); ax.set_ylabel("")


def barra_anio(fig, im, axs, niveles, label="Año", cada=1, **kw):
    if len(niveles[::cada]) > 41:
        cada = 2 * cada
    cb = fig.colorbar(im, ax=axs, label=label, ticks=niveles[::cada], extend="both", **kw)
    cb.ax.tick_params(labelsize=7 if len(niveles[::cada]) > 25 else 8)
    if kw.get("orientation") == "horizontal":
        cb.ax.tick_params(axis="x", labelrotation=90)
    return cb


def nota_escala(fig, texto=None, y=-0.02, hay_no_emerge=True):
    """Nota bajo los mapas del TOE. Con hay_no_emerge=False (ningun punto
    sin emerger) se omite la punta de arriba de la barra."""
    if texto is None:
        abajo = ("los puntos que emergen antes de 1995 (1990 significa \"1990 o antes\", porque es el primer año con V)")
        if hay_no_emerge:
            texto = (f"Barra de colores: la punta de arriba (rojo oscuro) marca los puntos que no emergen antes de {FIN}; "
                     f"la de abajo (morado oscuro), {abajo.replace('los puntos que', 'los que')}.")
        else:
            texto = f"Barra de colores: la punta de abajo (morado oscuro) marca {abajo}."
        texto += " Gris: tierra o punto sin datos en alguno de los modelos."
    import textwrap
    fig.text(0.5, y, textwrap.fill(texto, 170), ha="center", va="top", fontsize=8)


def mapa_fraccion(ax, da, cmap, titulo=None, letra=None):
    niv = np.arange(0, 101, 10)
    cm, norm = p0.discreta(cmap, niv)
    im = p0.mapa(ax, (100 * da).sel(lon=slice(*LON)), cm, norm, titulo, letra=letra)
    ejes_geo(ax)
    return im, niv



def figura_toe(campo, filas, titulo, robusta=False):
    """filas: lista de (ruido, ref, kappa, est). Franja 30S-30N + recuadro del Peru.
    robusta=True: escala ajustada a los anios presentes (percentiles 2-98) y
    puntos sin emergencia en blanco."""
    m = mapas()
    if robusta:
        datos = [m[campo].sel(referencia=r, ruido=ru, kappa=k, estacion=e) for ru, r, k, e in filas]
        niv = niveles_robustos(datos)
        fig, axs = plt.subplots(len(filas), 2, figsize=(12, 1.75 * len(filas) + 0.9), layout="constrained",
                                sharex="col", gridspec_kw=dict(width_ratios=ANCHOS_PERU), squeeze=False)
        for i, ((ruido, ref, kappa, est), da) in enumerate(zip(filas, datos)):
            da = da.where(oceano())
            tit = f"{NOM_RUIDO[ruido].capitalize()}, κ = {kappa}, {NOM_REF[ref]}, {NOM_EST[est]}"
            im = mapa_anio(axs[i, 0], da, niv, tit, letra=LETRAS[2 * i])
            mapa_anio(axs[i, 1], da, niv, "      Costa del Perú", letra=LETRAS[2 * i + 1], recuadro=True)
            marcar_no(axs[i, 0], da)
            marcar_no(axs[i, 1], da, recuadro=True)
        barra_anio(fig, im, axs, niv, label="Año de emergencia", shrink=0.8)
        hay_no = any(bool((d.isnull() & oceano()).any()) for d in datos)
        nota_escala(fig, (f"Blanco: no emerge antes de {FIN}. " if hay_no else "") + "Gris: tierra o sin datos.")
        fig.suptitle(titulo)
        return fig
    fig, axs = plt.subplots(len(filas), 2, figsize=(12, 1.75 * len(filas) + 0.9), layout="constrained", sharex="col",
                            gridspec_kw=dict(width_ratios=ANCHOS_PERU), squeeze=False)
    hay_no_emerge = False
    for i, (ruido, ref, kappa, est) in enumerate(filas):
        da = m[campo].sel(referencia=ref, ruido=ruido, kappa=kappa, estacion=est)
        da = rellenar_no_emerge(da, valido_conjunto() if campo == "toe_m1" else oceano())
        hay_no_emerge |= bool((da == NO_EMERGE).any())
        tit = f"{NOM_RUIDO[ruido].capitalize()}, κ = {kappa}, {NOM_REF[ref]}, {NOM_EST[est]}"
        im = mapa_anio(axs[i, 0], da, NIV_TOE, tit, letra=LETRAS[2 * i])
        mapa_anio(axs[i, 1], da, NIV_TOE, "      Costa del Perú", letra=LETRAS[2 * i + 1], recuadro=True)
    barra_anio(fig, im, axs, NIV_TOE, label="Año de emergencia", shrink=0.8)
    nota_escala(fig, hay_no_emerge=hay_no_emerge)
    fig.suptitle(titulo)
    return fig


# ---------------------------------------------------------------------
# Series y fracciones
# ---------------------------------------------------------------------

def fraccion_apilada(ax, d, x0=None, x1=FIN, leyenda=False, linea_obs=True):
    """Area apilada M, S, V en % (como 02_grafica.py de uncert_cmip). d: filas
    de particion.csv de una referencia, variable y estacion. Con linea_obs se
    marca, con linea negra punteada, el borde de V con el ruido observado
    (V_corr)."""
    d = d.dropna(subset=["T"]).sort_values("anio")
    x0 = x0 or int(d.anio.min())
    d = d[(d.anio >= x0) & (d.anio <= x1)]
    ax.stackplot(d.anio, 100 * d.fM, 100 * d.fS, 100 * d.fV, colors=[COL_FUENTE[k] for k in "MSV"],
                 labels=[NOM_FUENTE[k] for k in "MSV"], lw=0)
    if linea_obs:
        t_corr = d.V_corr + d.M + d.S
        ax.plot(d.anio, 100 * (1 - d.V_corr / t_corr), color="k", ls=":", lw=1.2,
                label="Borde de la variabilidad interna al nivel observado")
    ax.set_xlim(x0, x1)
    ax.set_ylim(0, 100)
    ax.margins(0, 0)
    ax.set_ylabel("Fracción de la incertidumbre [%]")
    if leyenda:
        ax.legend(loc="lower left", fontsize=8, frameon=True)


def leyenda_fraccion(fig, ncol=4, **kw):
    h = [Patch(color=COL_FUENTE[k], label=NOM_FUENTE[k]) for k in "MSV"]
    h.append(Line2D([], [], color="k", ls=":", lw=1.2, label="borde de la variabilidad interna al nivel observado"))
    fig.legend(handles=h, loc="outside lower center", ncol=ncol, frameon=False, fontsize=8, **kw)


def marcar_toe(ax, anio, y, color, marcador="o", texto=True, abajo=False, **kw):
    """Punto en el TOE; el anio va arriba a la izquierda o (abajo=True) abajo
    a la derecha, para que los de los dos ruidos no se tapen."""
    if np.isfinite(anio):
        ax.plot(anio, y, marker=marcador, color=color, ms=6, mec="k", mew=0.5, zorder=5, ls="", **kw)
        if texto:
            ax.annotate(f"{anio:.0f}", (anio, y), xytext=(4, -5) if abajo else (-4, 5),
                        textcoords="offset points", fontsize=7, color=color, fontweight="bold",
                        ha="left" if abajo else "right", va="top" if abajo else "bottom", zorder=6,
                        path_effects=[pe.withStroke(linewidth=2.5, foreground="w")])


def cajas_escenarios(ax, datos, pos, esc, ancho=0.25, censura=NO_EMERGE, fliers=True):
    """Cajas entre modelos (25-75, mediana, bigotes 10-90) de un escenario.
    Los NaN se dibujan como 'no emerge' (> FIN)."""
    c = COL_ESC[esc]
    datos = [censurar(np.asarray(d, float), censura) for d in datos]
    ax.boxplot(datos, positions=pos, widths=ancho * 0.85, whis=(10, 90), patch_artist=True, manage_ticks=False,
               showfliers=fliers, boxprops=dict(facecolor=c, edgecolor=c, lw=0.8, alpha=0.85),
               medianprops=dict(color="k", lw=1.2), whiskerprops=dict(color=c, lw=0.8),
               capprops=dict(color=c, lw=0.8), flierprops=dict(marker="o", ms=2, mfc=c, mec="none"))


def leyenda_escenarios(fig, escs=ESCS, extra=(), **kw):
    h = [Patch(color=COL_ESC[e], label=NOM_ESC[e]) for e in escs] + list(extra)
    fig.legend(handles=h, loc="outside lower center", ncol=len(h), frameon=False, fontsize=8, **kw)
