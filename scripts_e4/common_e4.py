#!/usr/bin/env python3
"""Utilidades compartidas por los scripts r00_*.py ... r08_*.py de E4
(actividad d) del TdR: particion de la incertidumbre, relacion
senal-ruido, tiempo de emergencia y tiempo de deteccion). Mismo patron
que common_e3.py: cada rXX sigue siendo ejecutable por separado y todas
las decisiones de metodo son constantes de este archivo.

Reusa de common_e3 (y, a traves de el, de common_e2) los escenarios,
los grupos de modelos y la lectura de cajas; aca vive solo lo propio
de E4:

  - series anuales y trimestrales (r01),
  - ajuste polinomial de 4.o orden (senal) y residuo (ruido) (r02),
  - particion V + M + S de Hawkins y Sutton (2009) con las
    modificaciones de Szabo y Szepszo (2016) (r03),
  - relacion senal-ruido y tiempo de emergencia, TOE (r04),
  - tiempo de deteccion, ToD, de Gopika et al. (2024) (r05).

Las funciones numericas trabajan sobre arreglos numpy con el tiempo
(anios) en el ULTIMO eje, para que r00 las pruebe con series sinteticas
exactamente igual que se usan con los datos reales.
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
E4_DIR = ROOT / "data/processed/e4"

sys.path.insert(0, str(ROOT / "scripts_e3"))
import common_e3 as c3  # noqa: E402  (escenarios, grupos, cajas, lectura de masked/)

c2 = c3.c2

# --- Conjuntos ----------------------------------------------------------

# Los tres escenarios descargados (decision del proyecto: sin prueba de
# sensibilidad con solo los dos del TdR).
ESCENARIOS = c3.ESCENARIOS

# Conjunto principal: los 15 modelos seleccionados en E2. Los productos
# de r01-r02 se calculan para los 40 (son baratos y quedan en la base de
# datos entregable); la particion, el TOE y el ToD usan este grupo.
GRUPO = "15"


def modelos_grupo(nombre=GRUPO):
    return c3.grupos()[nombre]


# --- Periodos -----------------------------------------------------------

# Referencia del cambio Delta T(t): 1951-1980, la unica (decision del
# usuario, 2026-12-22; antes 1985-2014 principal y 1951-1980 en
# paralelo). Son los primeros 30 anios del periodo de ajuste 1951-2098,
# que tambien es el inicio de la comparacion del ruido observado y de la
# regresion del ToD. No es la regla de Szabo y Szepszo (2016), que usan
# los 30 anios previos a los escenarios. La
# referencia solo desplaza la senal: no cambia el ajuste, ni V(t), ni
# M(t) (la varianza entre modelos de Delta T si cambia, porque cada
# modelo se desplaza por su propia media de referencia).
REFERENCIAS = {"1951-1980": (1951, 1980)}
REF_PRINCIPAL = "1951-1980"

# Periodo COMUN: todo el analisis usa solo los anios que tienen los 15
# modelos en los 3 escenarios (decision del equipo, 2026-11-25; es
# tambien lo que hace uncert_cmip, que corta todos los archivos al
# periodo comun). IITM-ESM (uno de los 15) empieza en 1901 y no tiene
# 2100 (ni 2099 en SSP3-7.0): el periodo comun es 1901-2098.
# verificar_comun() lo comprueba en r02 y r05.
COMUN = (1901, 2098)

# Ajuste polinomial: 1951-2098, el periodo de Szabo y Szepszo (2016,
# 1951-2100) recortado al periodo comun.
AJUSTE = (1951, COMUN[1])
GRADO = 4

# Observaciones (ERSSTv5): ultimo anio completo. El archivo llega a
# 2026-08, pero el promedio anual de 2026 no esta completo.
OBS_FIN = 2025

# Series guardadas por r01: todo el rango disponible (el analisis usa
# desde 1951).
SERIE = (1850, 2100)

# --- Variables y trimestres ---------------------------------------------

# Banda tropical 30S-30N (ponderada por cos(lat)): la de Gopika et al.
# (2024) para el indice de calentamiento W(t) y para la TSM relativa.
# E2/E3 usan 20S-20N para el RONI; se mantiene 30S-30N aca para seguir
# el metodo tal como fue publicado (el dominio de masked/ llega a 30S-30N).
TROPICAL30 = dict(lon1=0, lon2=360, lat1=-30, lat2=30)

# Variables analizadas. rel* = caja menos la banda tropical 30S-30N
# ("RSST" de Gopika et al.; misma idea que el cambio relativo de E3):
# retira el calentamiento de fondo y deja el patron.
VARIABLES = ["nino34", "nino12", "rel34", "rel12"]
VARIABLES_SERIE = ["nino34", "nino12", "trop30", "rel34", "rel12"]

# Promedio anual y los cuatro trimestres climatologicos. DJF se asigna
# al anio de enero (DJF 2000 = dic 1999 + ene-feb 2000). Un trimestre o
# anio con algun mes faltante queda NaN.
ESTACIONES = {
    "anual": list(range(1, 13)),
    "DJF": [12, 1, 2],
    "MAM": [3, 4, 5],
    "JJA": [6, 7, 8],
    "SON": [9, 10, 11],
}

# --- Metodo M1 (Szabo y Szepszo 2016) ----------------------------------

# V(t), convenciones de uncert_cmip (github.com/Japq91/uncert_cmip,
# 01_uncertainty.py), la implementacion de referencia del proyecto: la
# varianza se calcula en los 30 anios ANTERIORES a t, sin incluir t
# ([t-30, t-1]), y despues se aplica una media movil de 10 anios hacia
# atras (rolling(10, center=False), con los 10 valores completos). Con
# datos desde 1951, el primer V es de 1990 (anio inicial + 39). Szabo y
# Szepszo solo dicen "previous 30-year period" y "10-year moving average".
VENTANA_V = 30     # anios previos con que se recalcula V(t) cada anio
SUAVIZADO_V = 10   # media movil hacia atras aplicada a V(t)
KAPPAS = (1, 2)    # umbrales del TOE (G / sqrt(V) > kappa); Szabo usa 1,
                   # 2 es el umbral de "emergencia clara" de Hawkins y Sutton 2012
# Anio del TOE que se reporta: "toe_primero" = primer anio en que
# |G|/sqrt(V) > kappa, la definicion literal de Szabo y Szepszo (Ec.
# 12.9). "toe_sostenido" (desde el cual ya no vuelve a bajar) se guarda
# como control: coinciden en el 100 % del conjunto y en el 99.8 % de los
# casos por modelo.
TOE_COLUMNA = "toe_primero"
# Varianza entre modelos (M) y entre escenarios (S): varianza poblacional
# (ddof=0), como np.var en Hawkins y Sutton. Con 3 escenarios la eleccion
# importa (ddof=1 daria S 1.5 veces mayor): queda fija y documentada.
DDOF_MS = 0
# V(t) junta miles de valores (modelos x escenarios x 30 anios): el ddof
# es casi irrelevante; 0 como xarray .var() en uncert_cmip.
DDOF_V = 0

# --- Metodo M2, ToD (Gopika et al. 2024) --------------------------------

# Todo el ToD parte de 1951 (decision del usuario, 2026-12-23): las
# anomalias se calculan respecto de 1951-1980 (Gopika et al. usan
# 1891-1950; la base solo desplaza la constante b de la regresion y no
# cambia la pendiente ni su prueba) y el indice W se ajusta con datos
# desde 1951, sin el "zero padding" 1861-1920 de Gopika.
TOD_BASE = (1951, 1980)      # anomalias respecto de esta climatologia
# Inicio de la regresion [1951, T], el unico (decision del usuario,
# 2026-12-22): el mismo inicio que el ajuste polinomial y la referencia
# del TOE, para comparar ToD y TOE sobre el mismo periodo, y sin los
# datos anteriores a 1950, de poca cobertura. Gopika et al. empiezan en
# 1921. Modelos y ERSSTv5 usan el mismo inicio.
TOD_INICIO = 1951
# Primera ventana: 30 anios, [1951, 1980] (decision del usuario,
# 2026-12-23; antes 10). Con menos anios la pendiente depende de unos
# pocos Ninos o Ninas; 30 anios es tambien el largo de la referencia.
TOD_N_MIN = 30               # T >= TOD_INICIO + N_MIN - 1
TOD_ALFA = 0.05              # nivel de la prueba t (95 %)
# Direccion de la prueba, fijada a priori: calentamiento (+1, una cola)
# para la TSM de las cajas; dos colas (0) para la TSM relativa, cuyo
# signo no se conoce de antemano (Gopika et al. reportan enfriamiento
# relativo en el Pacifico sudeste).
TOD_DIRECCION = {"nino34": 1, "nino12": 1, "rel34": 0, "rel12": 0}
# Grados de libertad efectivos: ver n_efectivo(). "bretherton" es la
# adoptada; "gopika" (r^2 literal) se conserva para la comparacion de r00.
TOD_NEFF = "bretherton"


# =======================================================================
# Lectura y armado de series
# =======================================================================

def series_estacionales(mensual, anios_mensual_index):
    """mensual: arreglo (..., n_meses) con meses consecutivos que
    empiezan en enero; anios_mensual_index: DatetimeIndex de esos meses.
    Devuelve (anios, {estacion: arreglo (..., n_anios)}), con NaN donde
    falta algun mes del trimestre o del anio."""
    idx = pd.DatetimeIndex(anios_mensual_index)
    if idx[0].month != 1:
        raise ValueError("La serie mensual debe empezar en enero.")
    anios = np.arange(idx[0].year, idx[-1].year + 1)
    n = len(anios) * 12
    datos = np.full(mensual.shape[:-1] + (n,), np.nan)
    datos[..., :mensual.shape[-1]] = mensual
    por_mes = datos.reshape(mensual.shape[:-1] + (len(anios), 12))
    salida = {}
    for est, meses in ESTACIONES.items():
        partes = []
        for m in meses:
            col = por_mes[..., m - 1]
            if est == "DJF" and m == 12:
                # diciembre del anio anterior
                col = np.concatenate([np.full(col.shape[:-1] + (1,), np.nan), col[..., :-1]], axis=-1)
            partes.append(col)
        apilado = np.stack(partes, axis=-1)
        media = apilado.mean(axis=-1)  # NaN si falta algun mes
        salida[est] = media
    return anios, salida


def campo_estacional(paths, var, t0, t1):
    """Campo de uno o mas NetCDF de masked/ concatenados en el tiempo
    (p. ej. historical + escenario) -> (anios, X, lat, lon), con X de
    forma (estacion, lat*lon, anio) segun ESTACIONES, anios t0..t1."""
    import xarray as xr
    partes = []
    for p in paths:
        ds = xr.open_dataset(p)
        partes.append(c2._normalize_time(ds[var]))
    da = xr.concat(partes, dim="time").sortby("time")
    da = da.isel(time=~da.indexes["time"].duplicated())
    meses = pd.date_range(f"{t0}-01-01", f"{t1}-12-01", freq="MS")
    da = da.reindex(time=meses).transpose("lat", "lon", "time")
    anios, est = series_estacionales(da.values.reshape(-1, da.sizes["time"]), meses)
    return anios, np.stack([est[e] for e in ESTACIONES]), da.lat.values, da.lon.values


# =======================================================================
# Senal y ruido: ajuste polinomial
# =======================================================================

def _x_normalizado(anios):
    """Anios escalados a [-1, 1] para que polyfit de 4.o orden no quede
    mal condicionado (anios ~2000 elevados a la 4ta)."""
    a = np.asarray(anios, dtype=float)
    return (a - a.mean()) / (0.5 * (a.max() - a.min()))


def ajuste_polinomial(anios, y, grado=GRADO, min_validos=None):
    """Ajusta un polinomio de grado 'grado' a cada serie de y (tiempo en
    el ultimo eje). Devuelve (ajuste, residuo) con la forma de y. Series
    completas se ajustan juntas; las que tienen huecos, una por una con
    sus anios validos (si tienen al menos min_validos); el resto, NaN."""
    y = np.asarray(y, dtype=float)
    forma = y.shape
    plano = y.reshape(-1, forma[-1])
    x = _x_normalizado(anios)
    ajuste = np.full_like(plano, np.nan)
    finito = np.isfinite(plano)
    completas = finito.all(axis=1)
    if completas.any():
        coef = np.polyfit(x, plano[completas].T, grado)        # (grado+1, k)
        ajuste[completas] = (np.vander(x, grado + 1) @ coef).T
    if min_validos is None:
        min_validos = 3 * (grado + 1)
    for i in np.where(~completas & (finito.sum(axis=1) >= min_validos))[0]:
        m = finito[i]
        coef = np.polyfit(x[m], plano[i, m], grado)
        ajuste[i] = np.polyval(coef, x)
    ajuste = ajuste.reshape(forma)
    return ajuste, y - ajuste


def delta_referencia(anios, ajuste, ref):
    """Delta T(t) = ajuste(t) - media del ajuste en la referencia (Ec.
    12.1 de Szabo y Szepszo: la senal es el polinomio, no la serie
    cruda, de modo que la referencia no hereda el ruido de esos 30 anios)."""
    anios = np.asarray(anios)
    m = (anios >= ref[0]) & (anios <= ref[1])
    return ajuste - np.nanmean(ajuste[..., m], axis=-1, keepdims=True)


# =======================================================================
# Particion de la incertidumbre (M1)
# =======================================================================

def media_movil(v, largo=SUAVIZADO_V):
    """Media movil hacia atras de largo 'largo' sobre el ultimo eje (el
    valor de t promedia t-largo+1..t), exigiendo los 'largo' valores,
    como rolling(largo, center=False).mean() de xarray en uncert_cmip."""
    s = pd.DataFrame(np.atleast_2d(v).T)
    out = s.rolling(largo, center=False, min_periods=largo).mean().to_numpy().T
    return out.reshape(np.shape(v)).copy()


def varianza_interna(anios, residuo, ventana=VENTANA_V, suavizado=SUAVIZADO_V, ddof=DDOF_V):
    """V(t) de Szabo y Szepszo (Ec. 12.3, modificada): varianza de los
    residuos de TODAS las series de 'residuo' (todos los ejes salvo el
    ultimo se juntan: modelos, escenarios) en los 'ventana' anios
    anteriores a t ([t-ventana, t-1]); despues, media movil hacia atras
    de 'suavizado' anios. Mismas convenciones que uncert_cmip."""
    r = np.asarray(residuo, dtype=float)
    r = r.reshape(-1, r.shape[-1])
    n = r.shape[-1]
    v = np.full(n, np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        for j in range(ventana, n):
            bloque = r[:, j - ventana:j]
            bloque = bloque[np.isfinite(bloque)]
            if bloque.size > ddof + 1:
                v[j] = np.var(bloque, ddof=ddof)
    if suavizado and suavizado > 1:
        valido = np.isfinite(v)
        vs = media_movil(v, suavizado)
        vs[~valido] = np.nan
        v = vs
    return v


def particion(delta, v):
    """delta: (modelo, escenario, anio) con Delta T; v: V(t) (anio).
    Devuelve dict de arreglos (anio):
      G  = media de Delta T sobre modelos y escenarios       (Ec. 12.7)
      M  = media sobre escenarios de la varianza entre modelos (12.4)
      S  = varianza entre escenarios de la media multimodelo  (12.5)
      V, T = V + M + S                                         (12.6)
      fV, fM, fS = fraccion de T
      STN = G / sqrt(T)                                        (12.8)
      GV  = |G| / sqrt(V)  (lo que se compara con kappa, 12.9)"""
    d = np.asarray(delta, dtype=float)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        g = np.nanmean(d, axis=(0, 1))
        m = np.nanmean(np.nanvar(d, axis=0, ddof=DDOF_MS), axis=0)
        s = np.nanvar(np.nanmean(d, axis=0), axis=0, ddof=DDOF_MS)
        t = v + m + s
        out = {"G": g, "V": v, "M": m, "S": s, "T": t,
               "fV": v / t, "fM": m / t, "fS": s / t,
               "STN": g / np.sqrt(t), "GV": np.abs(g) / np.sqrt(v)}
    return out


# =======================================================================
# Tiempo de emergencia
# =======================================================================

def anio_sostenido(anios, cumple):
    """Primer anio desde el cual 'cumple' es True en TODOS los anios
    validos que siguen (hasta el final). NaN si el ultimo anio valido no
    cumple. 'cumple' puede traer NaN (anios sin dato): no cuentan."""
    anios = np.asarray(anios)
    c = np.asarray(cumple, dtype=float)
    valido = np.isfinite(c)
    if not valido.any():
        return np.nan
    a, c = anios[valido], c[valido].astype(bool)
    if not c[-1]:
        return np.nan
    no = np.where(~c)[0]
    return float(a[no[-1] + 1]) if no.size else float(a[0])


def anio_primero(anios, cumple):
    c = np.asarray(cumple, dtype=float)
    idx = np.where(np.isfinite(c) & (c > 0))[0]
    return float(np.asarray(anios)[idx[0]]) if idx.size else np.nan


def toe(anios, senal, ruido_var, kappa):
    """TOE de una senal frente a una varianza de ruido (ambas por anio).
    La senal se orienta con su signo al final del periodo (la TSM relativa
    puede enfriarse): cociente = senal*signo/sqrt(V). Devuelve
    (primer anio con cociente > kappa, anio desde el que se sostiene)."""
    s = np.asarray(senal, dtype=float)
    fin = s[np.isfinite(s)]
    signo = np.sign(fin[-1]) if fin.size and fin[-1] != 0 else 1.0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        coc = s * signo / np.sqrt(ruido_var)
        # cruce estricto (> kappa), como anio_umbral() de uncert_cmip
        cumple = np.where(np.isfinite(coc), coc > kappa, np.nan)
    return anio_primero(anios, cumple), anio_sostenido(anios, cumple)


# =======================================================================
# Tiempo de deteccion (Gopika et al. 2024)
# =======================================================================

def anomalia_base(anios, y, base=TOD_BASE):
    anios = np.asarray(anios)
    m = (anios >= base[0]) & (anios <= base[1])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        return y - np.nanmean(y[..., m], axis=-1, keepdims=True)


def verificar_comun(tos, numeros, anios=COMUN):
    """Corta si algun modelo de 'numeros' no tiene dato en todo 'anios'
    (todas las variables, estaciones y escenarios). tos: el DataArray
    tos(number, escenario, variable, estacion, anio) de r01."""
    t = tos.sel(number=list(numeros), anio=slice(*anios))
    if t.sizes["anio"] != anios[1] - anios[0] + 1 or bool(t.isnull().any()):
        falta = t.isnull().any(["escenario", "variable", "estacion"]).sum("anio")
        raise SystemExit(f"Periodo comun {anios} incompleto: anios sin dato por modelo\n"
                         f"{falta.to_series()[falta.to_series() > 0]}")


def indice_calentamiento(anios, trop_anual, fin, inicio=None, grado=GRADO):
    """W(t) de Gopika et al., desde 1951: anomalia anual de la TSM 30S-30N
    (respecto de TOD_BASE) ajustada con un polinomio de 4.o orden sobre
    [inicio, fin] (inicio = TOD_INICIO, 1951). Es una curva suave: el
    polinomio deja fuera las subidas y bajadas de cada anio (los Ninos en el
    promedio tropical) y queda el calentamiento forzado. Sin el "zero
    padding" 1861-1920 del articulo: no usa datos anteriores a 1951.
    Devuelve W en 'anios' (NaN fuera de [inicio, fin]). trop_anual: (..., anio)."""
    inicio = TOD_INICIO if inicio is None else inicio
    anios = np.asarray(anios)
    y = anomalia_base(anios, np.asarray(trop_anual, dtype=float))
    rango = (anios >= inicio) & (anios <= fin)
    w = np.full(y.shape, np.nan)
    aj, _ = ajuste_polinomial(anios[rango], y[..., rango], grado)
    w[..., rango] = aj
    return w


def _autocorr(x, nmax):
    x = x - x.mean()
    den = np.dot(x, x)
    if den == 0:
        return np.zeros(nmax)
    return np.array([np.dot(x[:-j], x[j:]) / den for j in range(1, nmax + 1)])


def n_efectivo(residuo, w=None, formula=None):
    """Grados de libertad efectivos de la pendiente, en la familia de
    Bayley y Hammersley (1946): n / sum_{|j|<=n/2} c(j), con la suma
    cortada en el primer rezago en que la autocorrelacion del residuo
    r_e(j) es <= 0 (mas alla son ruido de muestreo).

      formula="bretherton" (adoptada): c(j) = r_e(j) * r_w(j), producto
        de las autocorrelaciones del residuo y del regresor W (Bretherton
        et al. 1999, Ec. 31). Es la correcta para la pendiente de una
        regresion: como W(t) es suave (r_w ~ 1), equivale a corregir por
        la autocorrelacion del residuo sin elevarla al cuadrado.
      formula="gopika": c(j) = r_e(j)^2, tal como esta escrito en Gopika
        et al. (2024). Corresponde a dos series con la MISMA
        autocorrelacion; con W suave sobrestima n_eff y la prueba
        detecta de mas (r00 lo cuantifica con ruido AR(1))."""
    formula = formula or TOD_NEFF
    e = np.asarray(residuo, dtype=float)
    ok = np.isfinite(e)
    e = e[ok]
    n = e.size
    if n < 4:
        return float(n)
    nmax = n // 2
    re = _autocorr(e, nmax)
    corte = np.where(re <= 0)[0]
    k = corte[0] if corte.size else nmax
    re = re[:k]
    if formula == "gopika" or w is None:
        c = re * re
    else:
        rw = _autocorr(np.asarray(w, dtype=float)[ok], nmax)[:k]
        c = re * rw
    return n / (1.0 + 2.0 * float(np.sum(c)))


def pvalor_pendiente(w, y, direccion=1, formula=None):
    """Regresion y = a w + b (OLS). Devuelve (a, p, n_eff). El error
    estandar de a se infla con n_eff: se_eff = se*sqrt((n-2)/(n_eff-2)),
    gl = n_eff - 2. direccion: +1 (prueba de una cola, a > 0), -1 (a < 0)
    o 0 (dos colas). La direccion se fija ANTES de ver los datos: elegirla
    por el signo observado duplica la tasa de falsas detecciones."""
    m = np.isfinite(w) & np.isfinite(y)
    w, y = w[m], y[m]
    n = w.size
    if n < 4:
        return np.nan, np.nan, np.nan
    wc = w - w.mean()
    sxx = np.dot(wc, wc)
    if sxx == 0:
        return np.nan, np.nan, np.nan
    a = np.dot(wc, y - y.mean()) / sxx
    res = y - y.mean() - a * wc
    ne = min(n_efectivo(res, w, formula), float(n))
    if ne <= 2.5:
        return a, np.nan, ne
    se = np.sqrt(np.dot(res, res) / (n - 2) / sxx)
    se_eff = se * np.sqrt((n - 2) / (ne - 2))
    if se_eff == 0:
        return a, 0.0, ne
    tval = a / se_eff
    gl = ne - 2
    if direccion == 0:
        p = 2 * stats.t.sf(abs(tval), gl)
    else:
        p = stats.t.sf(direccion * tval, gl)
    return a, float(p), ne


def tod(anios, y, w, fin, direccion=1, inicio=TOD_INICIO, n_min=TOD_N_MIN, alfa=TOD_ALFA,
        formula=None):
    """ToD de una serie: para cada T en [inicio+n_min-1, fin] se regresa
    y sobre w en [inicio, T] y se prueba la pendiente (ver
    pvalor_pendiente). ToD = ultimo anio en que la pendiente se vuelve
    significativa y sigue siendolo hasta 'fin' (NaN si en 'fin' no lo es).
    Devuelve (tod, anios_T, pvalores, pendientes)."""
    anios = np.asarray(anios)
    y = np.asarray(y, dtype=float)
    w = np.asarray(w, dtype=float)
    sel = (anios >= inicio) & (anios <= fin)
    a_sel, y_sel, w_sel = anios[sel], y[sel], w[sel]
    ts = np.arange(inicio + n_min - 1, fin + 1)
    pv = np.full(ts.size, np.nan)
    pend = np.full(ts.size, np.nan)
    for i, T in enumerate(ts):
        k = a_sel <= T
        pend[i], pv[i], _ = pvalor_pendiente(w_sel[k], y_sel[k], direccion, formula)
    cumple = np.where(np.isfinite(pv), pv < alfa, np.nan)
    return anio_sostenido(ts, cumple), ts, pv, pend


# =======================================================================
# Version por punto de grilla (mapas, r09)
# =======================================================================
#
# Las mismas cuentas que arriba, vectorizadas sobre N series (puntos de
# grilla) que comparten los anios (y, en el ToD, el mismo W). r00
# comprueba que dan exactamente lo mismo que las versiones escalares.

def varianza_interna_acumulada(s1, s2, n, ventana=VENTANA_V, suavizado=SUAVIZADO_V):
    """V(t) a partir de sumas por anio de los residuos (s1 = suma, s2 =
    suma de cuadrados, n = cantidad de valores; arreglos (N, anio)),
    acumuladas sobre modelos y escenarios. Igual que varianza_interna:
    varianza de todos los valores de [t-ventana, t-1], suavizada con media
    movil hacia atras."""
    s1, s2, n = (np.asarray(a, dtype=float) for a in (s1, s2, n))
    c1, c2, cn = (np.cumsum(np.nan_to_num(a), axis=-1) for a in (s1, s2, n))
    pad = lambda c: np.concatenate([np.zeros(c.shape[:-1] + (1,)), c], axis=-1)  # noqa: E731
    c1, c2, cn = pad(c1), pad(c2), pad(cn)
    nt = s1.shape[-1]
    v = np.full(s1.shape, np.nan)
    if nt >= ventana:
        w1 = c1[..., ventana:] - c1[..., :-ventana]
        w2 = c2[..., ventana:] - c2[..., :-ventana]
        wn = cn[..., ventana:] - cn[..., :-ventana]
        with np.errstate(invalid="ignore", divide="ignore"):
            vv = (w2 - w1 * w1 / wn) / (wn - DDOF_V)
        vv[wn <= DDOF_V + 1] = np.nan
        v[..., ventana:] = vv[..., :-1]   # suma de [j-ventana, j-1] -> anio j
    if suavizado and suavizado > 1:
        valido = np.isfinite(v)
        forma = v.shape
        vs = media_movil(v.reshape(-1, nt), suavizado).reshape(forma)
        vs[~valido] = np.nan
        v = vs
    return v


def toe_primero_campo(anios, senal, ruido_var, kappa):
    """TOE (primer cruce) de N series: senal y ruido_var (N, anio). La
    senal se orienta con su signo en el ultimo anio valido, como toe()."""
    s = np.asarray(senal, dtype=float)
    v = np.asarray(ruido_var, dtype=float)
    anios = np.asarray(anios, dtype=float)
    ult = np.where(np.isfinite(s), s, np.nan)
    idx_ult = s.shape[-1] - 1 - np.argmax(np.isfinite(ult[..., ::-1]), axis=-1)
    fin = np.take_along_axis(ult, idx_ult[..., None], axis=-1)[..., 0]
    signo = np.where(np.isfinite(fin) & (fin != 0), np.sign(fin), 1.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        coc = s * signo[..., None] / np.sqrt(v)
    cumple = np.isfinite(coc) & (coc > kappa)
    hay = cumple.any(axis=-1)
    out = np.where(hay, anios[np.argmax(cumple, axis=-1)], np.nan)
    return out


def tod_campo(anios, y, w, fin, direccion=1, inicio=TOD_INICIO, n_min=TOD_N_MIN, alfa=TOD_ALFA,
              formula=None, devolver_p=False):
    """ToD de N series y (N, anio) con el mismo W (anio): igual que tod()
    aplicado a cada fila. Los anios en que W o todas las series son NaN se
    descartan (p. ej. 2100 en modelos sin ese anio); una fila con algun
    NaN en el resto de los anios (tierra) da NaN."""
    formula = formula or TOD_NEFF
    anios = np.asarray(anios)
    y = np.atleast_2d(np.asarray(y, dtype=float))
    w = np.asarray(w, dtype=float)
    sel = (anios >= inicio) & (anios <= fin) & np.isfinite(w) & np.isfinite(y).any(axis=0)
    a_sel, y_sel, w_sel = anios[sel], y[:, sel], w[sel]
    filas_ok = np.isfinite(y_sel).all(axis=1)
    yy = np.where(filas_ok[:, None], y_sel, 0.0)
    ts = np.arange(inicio + n_min - 1, fin + 1)
    pv = np.full((y.shape[0], ts.size), np.nan)
    for i, T in enumerate(ts):
        k = a_sel <= T
        n = int(k.sum())
        if n < 4:
            continue
        wk = w_sel[k]
        wc = wk - wk.mean()
        sxx = np.dot(wc, wc)
        if sxx == 0:
            continue
        yk = yy[:, k]
        ym = yk.mean(axis=1, keepdims=True)
        a = (yk - ym) @ wc / sxx
        res = yk - ym - a[:, None] * wc
        den = np.einsum("ij,ij->i", res, res)
        # autocorrelacion del residuo y de W, cortada en el primer r_e <= 0
        wcc = wc - wc.mean()
        denw = np.dot(wcc, wcc)
        suma = np.ones(y.shape[0])
        activo = den > 0
        for j in range(1, n // 2 + 1):
            if not activo.any():
                break
            with np.errstate(invalid="ignore", divide="ignore"):
                re = np.einsum("ij,ij->i", res[:, :-j], res[:, j:]) / den
            corta = activo & ~(re > 0)
            activo = activo & (re > 0)
            if formula == "gopika":
                c = re * re
            else:
                rw = np.dot(wcc[:-j], wcc[j:]) / denw if denw > 0 else 0.0
                c = re * rw
            suma = suma + np.where(activo, 2.0 * c, 0.0)
            del corta
        ne = np.minimum(n / suma, float(n))
        with np.errstate(invalid="ignore", divide="ignore"):
            se = np.sqrt(den / (n - 2) / sxx)
            se_eff = se * np.sqrt((n - 2) / (ne - 2))
            tval = a / se_eff
        gl = ne - 2
        if direccion == 0:
            p = 2 * stats.t.sf(np.abs(tval), gl)
        else:
            p = stats.t.sf(direccion * tval, gl)
        p = np.where(se_eff == 0, 0.0, p)
        p[ne <= 2.5] = np.nan
        pv[:, i] = p
    pv[~filas_ok] = np.nan
    # anio sostenido, fila por fila sin bucle: igual que anio_sostenido()
    valido = np.isfinite(pv)
    cumple = valido & (pv < alfa)
    no = valido & ~cumple
    nT = ts.size
    hay_valido = valido.any(axis=1)
    ult_valido = nT - 1 - np.argmax(valido[:, ::-1], axis=1)
    ult_cumple = cumple[np.arange(len(pv)), ult_valido]
    hay_no = no.any(axis=1)
    ult_no = nT - 1 - np.argmax(no[:, ::-1], axis=1)
    # primer valido despues del ultimo "no"
    idx = np.arange(nT)[None, :]
    despues = valido & (idx > np.where(hay_no, ult_no, -1)[:, None])
    primero = np.argmax(despues, axis=1)
    tod_out = np.where(hay_valido & ult_cumple, ts[primero].astype(float), np.nan)
    return (tod_out, ts, pv) if devolver_p else tod_out


# =======================================================================
# Utilidades de E/S
# =======================================================================

def requiere(path, paso):
    path = Path(path)
    if not path.exists():
        sys.exit(f"Falta {path}. Correr antes {paso}.")
    return path


def silenciar_nan():
    warnings.filterwarnings("ignore", category=RuntimeWarning)
