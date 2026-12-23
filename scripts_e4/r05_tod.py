#!/usr/bin/env python3
"""Paso r05 del calculo de E4: tiempo de deteccion (ToD) de Gopika et
al. (2024), metodo M2, para los 15 modelos (tres escenarios) y para
ERSSTv5.

Para cada serie Y (TSM o TSM relativa de una caja, anual o trimestral,
como anomalia respecto de common_e4.TOD_BASE, 1951-1980):

  1. Indice de calentamiento W(t): TSM anual 30S-30N del MISMO modelo y
     escenario (o de ERSSTv5), anomalia respecto de 1951-1980, ajustada
     con un polinomio de 4.o orden en 1951-fin (sin datos anteriores a
     1951). En los trimestres se usa el mismo W anual: W representa el
     forzamiento, no la estacion.
  2. Para cada T de 1980 a fin (ventana minima de 30 anios), regresion Y = a W + b en [1951, T] y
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

La regresion empieza en 1951 en los modelos y en ERSSTv5 (decision del
usuario, 2026-12-22; sin inicios alternativos): el mismo inicio que el
ajuste polinomial y la referencia 1951-1980 del TOE, para comparar ToD y
TOE sobre el mismo periodo, y sin los datos anteriores a 1950, de poca
cobertura. Gopika et al. empiezan en 1921.

Para comparar con lo observado en igualdad de condiciones, en los
modelos se calcula tambien el ToD con fin = 2025 (tod_2025): es la
pregunta "con los anios que hoy tiene ERSSTv5, este modelo ya
detectaria el calentamiento?".

Salidas (data/processed/e4/):
  tod.csv          fuente (modelo/obs), number, modelo, escenario,
                   variable, estacion, tod, tod_2025, pendiente_fin, p_fin;
  tod_pvalores.nc  p y pendiente(number, escenario, variable, estacion, T)
                   de los modelos y p_obs, pendiente_obs(variable,
                   estacion, T_obs): la curva de significancia y la
                   pendiente a_T de la regresion en [1951, T], para la
                   figura del metodo (Gopika et al., Fig. 2).

Uso: python3 scripts_e4/r05_tod.py   (~minutos)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_e4 as c4  # noqa: E402


def main():
    c4.silenciar_nan()
    ds = xr.open_dataset(c4.requiere(c4.E4_DIR / f"series_estacionales_{c4.SERIE[0]}-{c4.SERIE[1]}.nc", "r01"))
    c4.verificar_comun(ds.tos, c4.modelos_grupo())
    grupo = c4.modelos_grupo()
    ds = ds.sel(number=grupo)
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
    trop_o = ds.tos_obs.sel(variable="trop30", estacion="anual").values
    w_o = c4.indice_calentamiento(anios_o, trop_o, fin_obs)
    for iv, var in enumerate(c4.VARIABLES):
        for ie, est in enumerate(c4.ESTACIONES):
            y = c4.anomalia_base(anios_o, ds.tos_obs.sel(variable=var, estacion=est).values)
            t_o, _, pv, pend = c4.tod(anios_o, y, w_o, fin_obs, direccion=c4.TOD_DIRECCION[var])
            p_obs[iv, ie] = pv
            a_obs[iv, ie] = pend
            filas.append(dict(fuente="obs", number="ERSSTv5", modelo="ERSSTv5", escenario="historico",
                              variable=var, estacion=est, tod=t_o, tod_2025=t_o,
                              pendiente_fin=pend[-1], p_fin=pv[-1]))

    tabla = pd.DataFrame(filas)
    tabla.to_csv(c4.E4_DIR / "tod.csv", index=False, float_format="%.5g")
    xr.Dataset(
        {"p": (("number", "escenario", "variable", "estacion", "T"), p_mod),
         "pendiente": (("number", "escenario", "variable", "estacion", "T"), a_mod),
         "p_obs": (("variable", "estacion", "T_obs"), p_obs),
         "pendiente_obs": (("variable", "estacion", "T_obs"), a_obs)},
        coords={"number": grupo, "escenario": c4.ESCENARIOS, "variable": c4.VARIABLES,
                "estacion": list(c4.ESTACIONES), "T": ts_mod, "T_obs": ts_obs},
        attrs={"descripcion": "p de la pendiente de Y sobre W en [1951, T] (ver r05_tod.py)"},
    ).to_netcdf(c4.E4_DIR / "tod_pvalores.nc")

    print("Listo: tod.csv, tod_pvalores.nc", file=sys.stderr)
    m = tabla[tabla.fuente == "modelo"]
    r = m.groupby(["variable", "estacion"]).agg(
        mediana=("tod", lambda x: np.nanmedian(x.fillna(9999))),
        no_detecta=("tod", lambda x: int(x.isna().sum())),
        detecta_2025=("tod_2025", lambda x: int(x.notna().sum())))
    o = tabla[tabla.fuente == "obs"].set_index(["variable", "estacion"])[["tod", "p_fin"]]
    r = r.join(o.rename(columns={"tod": "obs", "p_fin": "p_obs"}))
    print(f"  ToD (15 modelos x 3 escenarios = 45 series; mediana con no detectado = 9999):", file=sys.stderr)
    print(r.to_string(float_format=lambda x: f"{x:.0f}" if abs(x) >= 100 else f"{x:.3g}"), file=sys.stderr)


if __name__ == "__main__":
    main()
