#!/usr/bin/env python3
"""Paso r08 del calculo de E4: mapas del anio de emergencia y de
deteccion, punto por punto de grilla (como Gopika et al. 2024), en todo
el dominio de masked/ (30S-30N, todas las longitudes, ~2 grados).

En cada punto de grilla se aplican EXACTAMENTE los metodos de las cajas
(funciones vectorizadas de common_e4, que r00 compara con las escalares):

  M1 (Szabo y Szepszo 2016), con los 15 modelos y los 3 escenarios:
    polinomio de 4.o orden 1951-2098 -> Delta T (dos referencias) y
    residuo; V(t) de los residuos de todos los modelos y escenarios del
    punto (30 anios previos, suavizado 10); M, S, G; TOE = primer anio
    con |G|/sqrt(V) > kappa. Ruido de los modelos y ruido observado (V
    reescalado por V_ERSSTv5 / V_modelos del punto, residuos 1951-2025).
    Ademas el TOE de cada modelo y escenario frente a su propio V.
  M2 (ToD de Gopika et al.): TSM y TSM relativa (punto menos la media
    30S-30N del mismo modelo), regresion sobre el W(t) de cada modelo y
    escenario (el de r05); modelos hasta 2098 y ERSSTv5 hasta 2025
    (regresion desde 1921 y desde 1960).

Promedio anual y trimestres DJF, MAM, JJA, SON.

Salida: data/processed/e4/mapas_toe_tod.nc
  toe_m1(referencia, ruido, kappa, estacion, lat, lon)        conjunto
  toe_m1_modelo(number, escenario, referencia, ruido, kappa, estacion, lat, lon)
  toe_m1_modelo_mediana(...)   mediana entre los pares con mar (NaN no emerge = >2098;
                               NaN si < 12 modelos con mar)
  fV, fM, fS, G (referencia, estacion, anio_clave, lat, lon)  anio_clave = 2050, 2090
  razon_ruido_obs(estacion, lat, lon)                         V_obs / V_modelos
  n_modelos(lat, lon)          modelos con mar en el punto; todo lo demas
                               se calcula solo donde los 15 tienen mar
  tod_modelo(number, escenario, variable, estacion, lat, lon) variable = sst, rsst
  tod_modelo_mediana, tod_frac_detecta (variable, estacion, lat, lon)
  tod_obs(inicio, variable, estacion, lat, lon)               inicio = 1921, 1960
  (NaN = no emerge / no detectado; tierra NaN en todas.)

Tarda ~55 min (el ToD es lo caro: ~3.5 min por modelo).

Uso: python3 scripts_e4/r08_mapas.py
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_e4 as c4  # noqa: E402

c2 = c4.c2
ANIOS_CLAVE = (2050, 2090)
VARS_TOD = ["sst", "rsst"]
CENSURA = 9999.0
# Solo se calcula donde los 15 modelos (y ERSSTv5) tienen mar: la misma
# regla del periodo comun (common_e4.COMUN), aplicada al espacio. En la
# costa las mascaras de tierra de los modelos difieren: se pierden ~470
# puntos costeros del dominio (5 de 35 en la caja Nino 1+2), que quedan
# en gris en los mapas. n_modelos guarda cuantos modelos tienen mar.
N_MIN_MODELOS = len(c4.modelos_grupo())


def mediana_censurada(x, mar, n_min):
    """Mediana sobre el eje 0 (pares modelo-escenario) contando NaN como
    'no emerge' (> 2098) SOLO donde el modelo tiene mar; los pares con tierra
    en el punto no cuentan. NaN si quedan menos de n_min pares con mar.
    mar: booleano que se difunde contra x (pares, ..., P)."""
    mar = np.broadcast_to(mar, x.shape)
    v = np.where(mar, np.where(np.isfinite(x), x, CENSURA), np.nan)
    m = np.nanmedian(v, axis=0)
    # con un numero par de pares la mediana puede promediar un anio con CENSURA:
    # cualquier mediana posterior al ultimo anio es 'no emerge'
    m = np.where(m > c4.AJUSTE[1], np.nan, m)
    n = mar.sum(axis=0)
    return np.where(n >= n_min, m, np.nan), n


def main():
    c4.silenciar_nan()
    t_ini = time.time()
    r01 = xr.open_dataset(c4.requiere(c4.E4_DIR / f"series_estacionales_{c4.SERIE[0]}-{c4.SERIE[1]}.nc", "r01"))
    c4.verificar_comun(r01.tos, c4.modelos_grupo())
    grupo = c4.modelos_grupo()
    escs = list(c4.ESCENARIOS)
    refs = list(c4.REFERENCIAS)
    ests = list(c4.ESTACIONES)
    ne, ns, nr, nm = len(ests), len(escs), len(refs), len(grupo)
    y0, y1 = c4.AJUSTE
    corto = (y0, c4.OBS_FIN)

    # grilla (la de masked/, comun a modelos y ERSSTv5)
    g0 = xr.open_dataset(c2.model_path(str(r01.model.sel(number=grupo[0]).values), "historical"))
    lat, lon = g0.lat.values, g0.lon.values
    P = lat.size * lon.size

    anios_fit = np.arange(y0, y1 + 1)
    nt = anios_fit.size
    # acumuladores del conjunto
    sum_d = np.zeros((nr, ns, ne, P, nt))
    sq_d = np.zeros((nr, ns, ne, P, nt))
    n_d = np.zeros((nr, ns, ne, P, nt))
    s1 = np.zeros((ne, P, nt)); s2 = np.zeros((ne, P, nt)); cnt = np.zeros((ne, P, nt))
    c_s1 = np.zeros((ne, P)); c_s2 = np.zeros((ne, P)); c_n = np.zeros((ne, P))
    ks = list(c4.KAPPAS)
    toe_mod = np.full((nm, ns, nr, 2, len(ks), ne, P), np.nan, dtype="float32")
    tod_mod = np.full((nm, ns, len(VARS_TOD), ne, P), np.nan, dtype="float32")
    var_corto_mod = np.zeros((nm, ne, P))
    mar_mod = np.zeros((nm, P), bool)        # el modelo tiene mar en el punto (anual)

    # --- ERSSTv5: varianza del residuo 1951-2025 (para el ruido observado) y ToD
    anios_o, Xo, _, _ = c4.campo_estacional([c2.obs_path()], "sst", 1854, c4.OBS_FIN)
    mo = (anios_o >= corto[0]) & (anios_o <= corto[1])
    _, res_o = c4.ajuste_polinomial(anios_o[mo], Xo[..., mo])
    v_obs = np.nanvar(res_o, axis=-1, ddof=c4.DDOF_V)                 # (est, P)
    trop_o = r01.tos_obs.sel(variable="trop30")                       # (est, anio_obs)
    w_o = c4.indice_calentamiento(anios_o, trop_o.sel(estacion="anual", anio_obs=anios_o).values, c4.OBS_FIN)
    tod_obs = np.full((2, len(VARS_TOD), ne, P), np.nan, dtype="float32")
    for ie, est in enumerate(ests):
        tr = trop_o.sel(estacion=est, anio_obs=anios_o).values
        for iv, vtod in enumerate(VARS_TOD):
            y = Xo[ie] - (tr if vtod == "rsst" else 0.0)
            y = c4.anomalia_base(anios_o, y)
            d = 1 if vtod == "sst" else 0
            for ii, ini in enumerate((c4.TOD_INICIO, c4.TOD_INICIO_OBS_ALT)):
                tod_obs[ii, iv, ie] = c4.tod_campo(anios_o, y, w_o, c4.OBS_FIN, direccion=d, inicio=ini)
    print(f"  ERSSTv5 listo ({time.time() - t_ini:.0f} s)", file=sys.stderr)

    # --- modelos
    for im, n in enumerate(grupo):
        modelo = str(r01.model.sel(number=n).values)
        t_m = time.time()
        deltas_m = np.full((nr, ns, ne, P, nt), np.nan, dtype="float32")
        m_s1 = np.zeros((ne, P, nt)); m_s2 = np.zeros((ne, P, nt)); m_cnt = np.zeros((ne, P, nt))
        m_c = [np.zeros((ne, P)), np.zeros((ne, P)), np.zeros((ne, P))]
        for js, esc in enumerate(escs):
            anios, X, _, _ = c4.campo_estacional(
                [c2.model_path(modelo, "historical"), c2.model_path(modelo, esc)], "tos", c4.SERIE[0], c4.SERIE[1])
            mf = (anios >= y0) & (anios <= y1)
            aj, res = c4.ajuste_polinomial(anios_fit, X[..., mf])
            for ir, ref in enumerate(refs):
                dl = c4.delta_referencia(anios_fit, aj, c4.REFERENCIAS[ref])
                deltas_m[ir, js] = dl
                fd = np.isfinite(dl)
                dl0 = np.where(fd, dl, 0.0)
                sum_d[ir, js] += dl0
                sq_d[ir, js] += dl0 * dl0
                n_d[ir, js] += fd
            fin_r = np.isfinite(res)
            r0 = np.where(fin_r, res, 0.0)
            for acc, val in ((s1, r0), (s2, r0 * r0), (cnt, fin_r)):
                acc += val
            for acc, val in ((m_s1, r0), (m_s2, r0 * r0), (m_cnt, fin_r)):
                acc += val
            # residuo corto (1951-2025), para la razon de ruido observado
            mc = (anios >= corto[0]) & (anios <= corto[1])
            _, rc = c4.ajuste_polinomial(anios[mc], X[..., mc])
            fc = np.isfinite(rc)
            rc0 = np.where(fc, rc, 0.0)
            for k, val in enumerate((rc0.sum(-1), (rc0 * rc0).sum(-1), fc.sum(-1))):
                m_c[k] += val
            # ToD
            tr = r01.tos.sel(number=n, escenario=esc, variable="trop30")
            w = c4.indice_calentamiento(anios, tr.sel(estacion="anual", anio=anios).values, y1)
            for ie, est in enumerate(ests):
                tre = tr.sel(estacion=est, anio=anios).values
                for iv, vtod in enumerate(VARS_TOD):
                    y = c4.anomalia_base(anios, X[ie] - (tre if vtod == "rsst" else 0.0))
                    tod_mod[im, js, iv, ie] = c4.tod_campo(anios, y, w, y1, direccion=1 if vtod == "sst" else 0)
        # V del modelo y razon de ruido observado del modelo
        mar_mod[im] = m_cnt[0].sum(-1) > 0
        v_m = c4.varianza_interna_acumulada(m_s1, m_s2, m_cnt)
        with np.errstate(invalid="ignore", divide="ignore"):
            var_c = (m_c[1] - m_c[0] ** 2 / m_c[2]) / (m_c[2] - c4.DDOF_V)
        var_corto_mod[im] = var_c
        for k, val in enumerate(m_c):
            (c_s1, c_s2, c_n)[k][...] += val
        razon_m = v_obs / var_c
        for ir in range(nr):
            for js in range(ns):
                for ie in range(ne):
                    for ik, kap in enumerate(ks):
                        toe_mod[im, js, ir, 0, ik, ie] = c4.toe_primero_campo(
                            anios_fit, deltas_m[ir, js, ie], v_m[ie], kap)
                        toe_mod[im, js, ir, 1, ik, ie] = c4.toe_primero_campo(
                            anios_fit, deltas_m[ir, js, ie], v_m[ie] * razon_m[ie][:, None], kap)
        print(f"  {n} {modelo} ({time.time() - t_m:.0f} s)", file=sys.stderr)

    # --- conjunto
    V = c4.varianza_interna_acumulada(s1, s2, cnt)                        # (est, P, t)
    with np.errstate(invalid="ignore", divide="ignore"):
        v_mod_corto = (c_s2 - c_s1 ** 2 / c_n) / (c_n - c4.DDOF_V)
    razon = v_obs / v_mod_corto                                           # (est, P)
    with np.errstate(invalid="ignore", divide="ignore"):
        n_ok = np.where(n_d >= N_MIN_MODELOS, n_d, np.nan)
        media_s = sum_d / n_ok                                            # (ref, esc, est, P, t)
        var_m = np.maximum(sq_d / n_ok - media_s ** 2, 0.0)               # ddof = 0 (DDOF_MS)
    n_modelos = n_d[0, :, 0].min(axis=0)                                  # (P, t), anual
    n_modelos = np.where(np.isnan(v_obs[0]), np.nan, np.nanmax(n_modelos, axis=-1))
    # V del conjunto con el mismo minimo de modelos
    V = np.where((n_modelos >= N_MIN_MODELOS)[None, :, None], V, np.nan)
    assert c4.DDOF_MS == 0
    G = media_s.mean(axis=1)
    M = var_m.mean(axis=1)
    S = media_s.var(axis=1, ddof=c4.DDOF_MS)
    T = V[None] + M + S
    toe_c = np.full((nr, 2, len(ks), ne, P), np.nan, dtype="float32")
    for ir in range(nr):
        for ie in range(ne):
            for ik, kap in enumerate(ks):
                toe_c[ir, 0, ik, ie] = c4.toe_primero_campo(anios_fit, G[ir, ie], V[ie], kap)
                toe_c[ir, 1, ik, ie] = c4.toe_primero_campo(anios_fit, G[ir, ie], V[ie] * razon[ie][:, None], kap)
    ic = [int(np.where(anios_fit == a)[0][0]) for a in ANIOS_CLAVE]
    frac = {k: np.moveaxis(x[..., ic], -1, 2) for k, x in
            (("fV", V[None] / T), ("fM", M / T), ("fS", S / T), ("G", G))}  # (ref, est, anio_clave, P)

    # --- salida
    shp = (lat.size, lon.size)
    R = lambda a: a.reshape(a.shape[:-1] + shp).astype("float32")  # noqa: E731
    toe_mod_r = R(toe_mod)
    dims_toe = ("number", "escenario", "referencia", "ruido", "kappa", "estacion", "lat", "lon")
    flat_mod = toe_mod_r.reshape((nm * ns,) + toe_mod_r.shape[2:])
    out = xr.Dataset(
        {"toe_m1": (("referencia", "ruido", "kappa", "estacion", "lat", "lon"), R(toe_c)),
         "toe_m1_modelo": (dims_toe, toe_mod_r),
         **{k: (("referencia", "estacion", "anio_clave", "lat", "lon"), R(v)) for k, v in frac.items()},
         "razon_ruido_obs": (("estacion", "lat", "lon"), R(razon)),
         "n_modelos": (("lat", "lon"), n_modelos.reshape(shp).astype("float32")),
         "tod_modelo": (("number", "escenario", "variable", "estacion", "lat", "lon"), R(tod_mod)),
         "tod_obs": (("inicio", "variable", "estacion", "lat", "lon"), R(tod_obs))},
        coords={"number": grupo, "escenario": escs, "referencia": refs, "ruido": ["modelos", "obs"],
                "kappa": ks, "estacion": ests, "anio_clave": list(ANIOS_CLAVE), "variable": VARS_TOD,
                "inicio": [c4.TOD_INICIO, c4.TOD_INICIO_OBS_ALT], "lat": lat, "lon": lon})
    # medianas entre los pares modelo-escenario con mar (todos los modelos)
    mar_pares = np.repeat(mar_mod, ns, axis=0)                           # (nm*ns, P), orden de flat_mod
    n_min = N_MIN_MODELOS * ns
    med, _ = mediana_censurada(flat_mod.reshape(flat_mod.shape[:-2] + (P,)),
                               mar_pares.reshape((nm * ns,) + (1,) * (flat_mod.ndim - 3) + (P,)), n_min)
    out["toe_m1_modelo_mediana"] = (dims_toe[2:], R(med))
    tm = tod_mod.reshape((nm * ns,) + tod_mod.shape[2:])                  # (pares, var, est, P)
    mar_t = mar_pares[:, None, None, :]
    med, n_mar = mediana_censurada(tm, mar_t, n_min)
    out["tod_modelo_mediana"] = (("variable", "estacion", "lat", "lon"), R(med))
    with np.errstate(invalid="ignore", divide="ignore"):
        frac_det = (np.isfinite(tm) & mar_t).sum(axis=0) / n_mar
    frac_det = np.where(n_mar >= n_min, frac_det, np.nan)
    frac_det = R(frac_det)
    out["tod_frac_detecta"] = (("variable", "estacion", "lat", "lon"), frac_det)
    # todo (salvo n_modelos) solo donde los 15 modelos y ERSSTv5 tienen mar
    comun = out.n_modelos >= N_MIN_MODELOS
    for v in out.data_vars:
        if v != "n_modelos" and {"lat", "lon"} <= set(out[v].dims):
            out[v] = out[v].where(comun)
    out.attrs["descripcion"] = (
        "Anio de emergencia (M1, Szabo y Szepszo 2016) y de deteccion (ToD, Gopika et al. 2024) por punto "
        f"de grilla; {nm} modelos x {ns} escenarios; NaN = no emerge/no detectado (o tierra). Ver r08_mapas.py.")
    enc = {v: {"zlib": True, "complevel": 4} for v in out.data_vars}
    path = c4.E4_DIR / "mapas_toe_tod.nc"
    out.to_netcdf(path, encoding=enc)

    # control: promedio de los mapas en las cajas frente al resultado de las cajas no es
    # comparable (la caja promedia ruido), pero el orden de magnitud si
    q = out.toe_m1.sel(referencia=c4.REF_PRINCIPAL, kappa=1, estacion="anual")
    for caja in ("nino34", "nino12"):
        b = c2.BOXES[caja]
        sub = q.sel(lon=slice(b["lon1"], b["lon2"]))
        sub = sub.sel(lat=slice(b["lat2"], b["lat1"])) if lat[0] > lat[-1] else sub.sel(lat=slice(b["lat1"], b["lat2"]))
        print(f"  {caja}: TOE M1 por punto (anual, k=1, ref {c4.REF_PRINCIPAL}), mediana en la caja: "
              f"modelos {float(sub.sel(ruido='modelos').median()):.0f}, obs {float(sub.sel(ruido='obs').median()):.0f}",
              file=sys.stderr)
    print(f"Listo: {path} ({(time.time() - t_ini) / 60:.1f} min)", file=sys.stderr)


if __name__ == "__main__":
    main()
