#!/usr/bin/env python3
"""Paso r05 del calculo de E4: tiempo de deteccion (ToD) de Gopika et
al. (2024), metodo M2, para los 15 modelos (tres escenarios) y para
ERSSTv5.

Para cada serie Y (TSM o TSM relativa de una caja, anual o trimestral,
como anomalia respecto de common_e4.TOD_BASE, 1901-1950):

  1. Indice de calentamiento W(t): TSM anual 30S-30N del MISMO modelo y
     escenario (o de ERSSTv5), anomalia respecto de 1901-1950 (TOD_BASE), puesta en
     cero en 1861-1920 ("zero padding") y ajustada con un polinomio de
     4.o orden en 1861-fin. En los trimestres se usa el mismo W anual:
     W representa el forzamiento, no la estacion.
  2. Para cada T de 1930 a fin, regresion Y = a W + b en [1921, T] y
     prueba t de la pendiente con grados de libertad efectivos
     (common_e4.pvalor_pendiente). Direccion fijada a priori: una cola
     (calentamiento) para nino34/nino12, dos colas para rel34/rel12.
  3. ToD = ultimo anio en que la pendiente se vuelve significativa al
     95 % y sigue siendolo hasta 'fin' (2098, fin del periodo comun, en los modelos; 2025, el
     ultimo anio completo, en ERSSTv5). NaN = no detectado.

Dos desviaciones de la formula publicada, ambas justificadas y medidas
en r00: n_eff con el producto de autocorrelaciones residuo x W
(Bretherton et al. 1999) en lugar de r^2, y direccion de la prueba fija
de antemano. Con la formula literal, r00 obtiene 9-13 % de falsas
detecciones frente al 5 % nominal.

Solo en ERSSTv5 se repite el ToD con la regresion desde 1960
(tod_ini1960, pendiente_fin_ini1960, p_fin_ini1960), para ver cuanto
depende la deteccion de los datos mas antiguos, con menos cobertura.
Es una decision de este estudio: Gopika et al. empiezan en 1921 y solo
restringen a post-1960 en el Indico occidental.

Variantes del ToD observado (tod_obs_variantes.csv): la TSM anual de
nino34 y nino12 en ERSSTv5 se repite con fin 2025 y 2022 (el fin de
Gopika et al.) y con las dos formulas de n_eff ("bretherton", la
adoptada, y "gopika", r_e^2 como en el articulo), para cada anio de
inicio de INICIOS_OBS. Separa si la diferencia con su Fig. 9a viene del
fin de la serie, de la formula o de la region (Anexo del informe). Se
agrega la caja del Pacifico ecuatorial oriental de Gopika et al.
(variable = eep_gopika, EEP_GOPIKA) para comparar directamente con su
Fig. 9a.

Para comparar con lo observado en igualdad de condiciones, en los
modelos se calcula tambien el ToD con fin = 2025 (tod_2025): es la
pregunta "con los anios que hoy tiene ERSSTv5, este modelo ya
detectaria el calentamiento?".

Salidas (data/processed/e4/):
  tod.csv          fuente (modelo/obs), number, modelo, escenario,
                   variable, estacion, tod, tod_2025, pendiente_fin, p_fin;
                   en ERSSTv5 ademas tod_ini1960, pendiente_fin_ini1960, p_fin_ini1960
  tod_pvalores.nc  p y pendiente(number, escenario, variable, estacion, T)
                   de los modelos y p_obs, pendiente_obs(variable,
                   estacion, T_obs): la curva de significancia y la
                   pendiente a_T de la regresion en [1921, T], para la
                   figura del metodo (Gopika et al., Fig. 2).
  tod_obs_inicio.csv  ToD de ERSSTv5 segun el anio de inicio de la
                   regresion, de 1890 a 1980 cada 5 anios (Gopika et al.,
                   Fig. 9): variable, estacion, inicio, tod, p_fin.
  tod_obs_variantes.csv  ToD de ERSSTv5 (TSM anual, nino34, nino12 y la
                   caja EEP de Gopika et al.) segun
                   fin (2025, 2022), formula de n_eff e inicio: variable,
                   fin, formula, inicio, tod, p_fin.

Uso: python3 scripts_e4/r05_tod.py               (todo; ~minutos)
     python3 scripts_e4/r05_tod.py variantes     (solo tod_obs_variantes.csv)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_e4 as c4  # noqa: E402

# Anios de inicio de la regresion para la sensibilidad del ToD observado
# (Gopika et al. 2024, Fig. 9: de 1890 a 1980).
INICIOS_OBS = list(range(1890, 1981, 5))
# Variantes del ToD observado: fin de la serie y formula de n_eff.
FINES_VARIANTES = (c4.OBS_FIN, 2022)
FORMULAS_VARIANTES = ("bretherton", "gopika")
VARS_VARIANTES = ("nino34", "nino12")
# Caja del Pacifico ecuatorial oriental (EEP) de Gopika et al. (2024),
# tomada de Ying et al. (2022). El articulo no da sus coordenadas; se
# midieron sobre el recuadro azul de su Fig. 2c-d (~2S-2N, 180-100W).
EEP_GOPIKA = dict(lon1=180, lon2=260, lat1=-2, lat2=2)


def serie_obs_caja(caja):
    """TSM anual de ERSSTv5 promediada en 'caja' (ponderada por cos(lat)),
    con el mismo criterio de r01. Devuelve (anios, serie)."""
    m = c4.c2.box_series(c4.c2.obs_path(), caja, "sst", weighted=True)
    m = m.drop_vars([v for v in m.coords if v != "time"])
    anios, est = c4.series_estacionales(m.values[None], pd.DatetimeIndex(m.time.values))
    return anios, est["anual"][0]


def variantes_obs(ds):
    """ToD de ERSSTv5 (TSM anual) con fin 2025 y 2022 y con las dos formulas
    de n_eff, para cada anio de inicio. W se recalcula con cada fin, como
    en el metodo (polinomio ajustado hasta el ultimo anio usado)."""
    anios_o = ds.anio_obs.values
    trop_o = ds.tos_obs.sel(variable="trop30", estacion="anual").values
    filas = []
    for fin in FINES_VARIANTES:
        w = c4.indice_calentamiento(anios_o, trop_o, fin)
        for var in VARS_VARIANTES:
            y = c4.anomalia_base(anios_o, ds.tos_obs.sel(variable=var, estacion="anual").values)
            for formula in FORMULAS_VARIANTES:
                for ini in INICIOS_OBS:
                    t, _, pv, _ = c4.tod(anios_o, y, w, fin, direccion=c4.TOD_DIRECCION[var],
                                         inicio=ini, formula=formula)
                    filas.append(dict(variable=var, fin=fin, formula=formula, inicio=ini, tod=t, p_fin=pv[-1]))
    # la caja EEP de Gopika et al., con el mismo W y las mismas variantes
    anios_e, eep = serie_obs_caja(EEP_GOPIKA)
    eep = pd.Series(eep, index=anios_e).reindex(anios_o).values
    for fin in FINES_VARIANTES:
        w = c4.indice_calentamiento(anios_o, trop_o, fin)
        y = c4.anomalia_base(anios_o, eep)
        for formula in FORMULAS_VARIANTES:
            for ini in INICIOS_OBS:
                t, _, pv, _ = c4.tod(anios_o, y, w, fin, direccion=1, inicio=ini, formula=formula)
                filas.append(dict(variable="eep_gopika", fin=fin, formula=formula, inicio=ini, tod=t,
                                  p_fin=pv[-1]))
    d = pd.DataFrame(filas)
    d.to_csv(c4.E4_DIR / "tod_obs_variantes.csv", index=False, float_format="%.5g")
    print("Listo: tod_obs_variantes.csv", file=sys.stderr)
    for var in (*VARS_VARIANTES, "eep_gopika"):
        tab = d[d.variable == var].pivot_table(index="inicio", columns=["fin", "formula"], values="tod")
        print(f"  ToD de ERSSTv5, {var} anual (NaN = no detectado):", file=sys.stderr)
        print(tab.to_string(float_format=lambda x: f"{x:.0f}"), file=sys.stderr)
    return d


def main():
    c4.silenciar_nan()
    ds = xr.open_dataset(c4.requiere(c4.E4_DIR / f"series_estacionales_{c4.SERIE[0]}-{c4.SERIE[1]}.nc", "r01"))
    c4.verificar_comun(ds.tos, c4.modelos_grupo())
    grupo = c4.modelos_grupo()
    ds = ds.sel(number=grupo)
    if len(sys.argv) > 1 and sys.argv[1] == "variantes":
        variantes_obs(ds)
        return
    anios = ds.anio.values
    fin_mod = c4.AJUSTE[1]
    fin_obs = c4.OBS_FIN

    ts_mod = np.arange(c4.TOD_INICIO + c4.TOD_N_MIN - 1, fin_mod + 1)
    ts_obs = np.arange(c4.TOD_INICIO + c4.TOD_N_MIN - 1, fin_obs + 1)
    p_mod = np.full((len(grupo), len(c4.ESCENARIOS), len(c4.VARIABLES), len(c4.ESTACIONES), ts_mod.size), np.nan)
    p_obs = np.full((len(c4.VARIABLES), len(c4.ESTACIONES), ts_obs.size), np.nan)
    a_mod = np.full_like(p_mod, np.nan)
    a_obs = np.full_like(p_obs, np.nan)
    filas = []

    for im, n in enumerate(grupo):
        modelo = str(ds.model.sel(number=n).values)
        print(f"  {n} {modelo} ...", file=sys.stderr)
        for js, esc in enumerate(c4.ESCENARIOS):
            trop = ds.tos.sel(number=n, escenario=esc, variable="trop30", estacion="anual").values
            w = c4.indice_calentamiento(anios, trop, fin_mod)
            for iv, var in enumerate(c4.VARIABLES):
                for ie, est in enumerate(c4.ESTACIONES):
                    y = c4.anomalia_base(anios, ds.tos.sel(number=n, escenario=esc, variable=var,
                                                           estacion=est).values)
                    d = c4.TOD_DIRECCION[var]
                    t_fin, _, pv, pend = c4.tod(anios, y, w, fin_mod, direccion=d)
                    p_mod[im, js, iv, ie] = pv
                    a_mod[im, js, iv, ie] = pend
                    # mismo modelo, cortado en el ultimo anio observado
                    w25 = c4.indice_calentamiento(anios, trop, fin_obs)
                    t_25, _, _, _ = c4.tod(anios, y, w25, fin_obs, direccion=d)
                    filas.append(dict(fuente="modelo", number=n, modelo=modelo, escenario=esc,
                                      variable=var, estacion=est, tod=t_fin, tod_2025=t_25,
                                      pendiente_fin=pend[-1], p_fin=pv[-1]))

    anios_o = ds.anio_obs.values
    filas_ini = []
    trop_o = ds.tos_obs.sel(variable="trop30", estacion="anual").values
    w_o = c4.indice_calentamiento(anios_o, trop_o, fin_obs)
    for iv, var in enumerate(c4.VARIABLES):
        for ie, est in enumerate(c4.ESTACIONES):
            y = c4.anomalia_base(anios_o, ds.tos_obs.sel(variable=var, estacion=est).values)
            t_o, _, pv, pend = c4.tod(anios_o, y, w_o, fin_obs, direccion=c4.TOD_DIRECCION[var])
            p_obs[iv, ie] = pv
            a_obs[iv, ie] = pend
            for ini in INICIOS_OBS:
                t_i, _, pv_i, _ = c4.tod(anios_o, y, w_o, fin_obs, direccion=c4.TOD_DIRECCION[var], inicio=ini)
                filas_ini.append(dict(variable=var, estacion=est, inicio=ini, tod=t_i, p_fin=pv_i[-1]))
            t_alt, _, pv_alt, pend_alt = c4.tod(anios_o, y, w_o, fin_obs, direccion=c4.TOD_DIRECCION[var],
                                                inicio=c4.TOD_INICIO_OBS_ALT)
            filas.append(dict(fuente="obs", number="ERSSTv5", modelo="ERSSTv5", escenario="historico",
                              variable=var, estacion=est, tod=t_o, tod_2025=t_o,
                              pendiente_fin=pend[-1], p_fin=pv[-1], tod_ini1960=t_alt,
                              pendiente_fin_ini1960=pend_alt[-1], p_fin_ini1960=pv_alt[-1]))

    tabla = pd.DataFrame(filas)
    tabla.to_csv(c4.E4_DIR / "tod.csv", index=False, float_format="%.5g")
    xr.Dataset(
        {"p": (("number", "escenario", "variable", "estacion", "T"), p_mod),
         "pendiente": (("number", "escenario", "variable", "estacion", "T"), a_mod),
         "p_obs": (("variable", "estacion", "T_obs"), p_obs),
         "pendiente_obs": (("variable", "estacion", "T_obs"), a_obs)},
        coords={"number": grupo, "escenario": c4.ESCENARIOS, "variable": c4.VARIABLES,
                "estacion": list(c4.ESTACIONES), "T": ts_mod, "T_obs": ts_obs},
        attrs={"descripcion": "p de la pendiente de Y sobre W en [1921, T] (ver r05_tod.py)"},
    ).to_netcdf(c4.E4_DIR / "tod_pvalores.nc")

    pd.DataFrame(filas_ini).to_csv(c4.E4_DIR / "tod_obs_inicio.csv", index=False, float_format="%.5g")
    print("Listo: tod.csv, tod_pvalores.nc, tod_obs_inicio.csv", file=sys.stderr)
    variantes_obs(ds)
    m = tabla[tabla.fuente == "modelo"]
    r = m.groupby(["variable", "estacion"]).agg(
        mediana=("tod", lambda x: np.nanmedian(x.fillna(9999))),
        no_detecta=("tod", lambda x: int(x.isna().sum())),
        detecta_2025=("tod_2025", lambda x: int(x.notna().sum())))
    o = tabla[tabla.fuente == "obs"].set_index(["variable", "estacion"])[["tod", "p_fin", "tod_ini1960", "p_fin_ini1960"]]
    r = r.join(o.rename(columns={"tod": "obs_1921", "p_fin": "p_1921", "tod_ini1960": "obs_1960",
                                 "p_fin_ini1960": "p_1960"}))
    print(f"  ToD (15 modelos x 3 escenarios = 45 series; mediana con no detectado = 9999):", file=sys.stderr)
    print(r.to_string(float_format=lambda x: f"{x:.0f}" if abs(x) >= 100 else f"{x:.3g}"), file=sys.stderr)


if __name__ == "__main__":
    main()
