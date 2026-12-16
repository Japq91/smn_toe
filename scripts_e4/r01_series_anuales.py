#!/usr/bin/env python3
"""Paso r01 del calculo de E4: series anuales y trimestrales (DJF, MAM,
JJA, SON) de la TSM en Nino 3.4, Nino 1+2, la banda tropical 30S-30N y
la TSM relativa (caja menos banda tropical), para los 40 modelos (tres
escenarios) y para ERSSTv5.

Nino 3.4 y Nino 1+2 se leen de la serie mensual de E3
(series_cajas_1850-2100.nc, q01), que ya tiene historical + escenario
concatenados; la banda 30S-30N se extrae aca de masked/ (E3 solo tiene
20S-20N), con el mismo criterio de promedio (ponderado por cos(lat)).
Las cajas Nino usan el promedio simple de E2/E3.

Trimestres: DJF se asigna al anio de enero; un anio o trimestre con
algun mes faltante queda NaN (ver common_e4.series_estacionales).

Salidas (data/processed/e4/):
  series_estacionales_1850-2100.nc
    tos(number, escenario, variable, estacion, anio)   modelos  [degC]
    tos_obs(variable, estacion, anio_obs)              ERSSTv5  [degC]
  con variable en {nino34, nino12, trop30, rel34, rel12} y estacion en
  {anual, DJF, MAM, JJA, SON}; coordenadas auxiliares model y
  seleccionado (los 15 de E2) sobre number.

Uso: python3 scripts_e4/r01_series_anuales.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_e4 as c4  # noqa: E402

c3, c2 = c4.c3, c4.c2


def tropical30_modelo(model, meses):
    """Serie mensual 30S-30N, historical + cada escenario, reindexada a
    'meses' (NaN donde falta). Devuelve arreglo (escenario, mes)."""
    hist = c2.box_series(c2.model_path(model, "historical"), c4.TROPICAL30, "tos", weighted=True)
    salida = []
    for esc in c4.ESCENARIOS:
        fut = c2.box_series(c2.model_path(model, esc), c4.TROPICAL30, "tos", weighted=True)
        s = xr.concat([hist, fut], dim="time").sortby("time")
        s = s.drop_vars([v for v in s.coords if v != "time"])
        s = s.groupby("time").first()  # por si algun modelo repite el mes de empalme
        salida.append(s.reindex(time=meses).values)
    return np.stack(salida)


def con_relativas(arr, eje_var, nombres):
    """Agrega rel34 = nino34 - trop30 y rel12 = nino12 - trop30 sobre el
    eje de variables."""
    i34, i12, itr = (nombres.index(k) for k in ("nino34", "nino12", "trop30"))
    take = lambda i: np.take(arr, [i], axis=eje_var)  # noqa: E731
    return np.concatenate([arr, take(i34) - take(itr), take(i12) - take(itr)], axis=eje_var)


def main():
    c4.E4_DIR.mkdir(parents=True, exist_ok=True)
    ds3 = c3.series_cajas()
    meses = pd.DatetimeIndex(ds3.time.values)
    numbers = ds3.number.values.tolist()
    models = ds3.model.values.tolist()

    # Nino 3.4 y Nino 1+2 de E3: (number, escenario, caja, time)
    cajas = ds3.tos.sel(escenario=c4.ESCENARIOS, caja=["nino34", "nino12"]).values.astype(float)

    trop = np.empty((len(numbers), len(c4.ESCENARIOS), 1, len(meses)))
    for i, (n, m) in enumerate(zip(numbers, models)):
        print(f"  {n} {m}: banda 30S-30N ...", file=sys.stderr)
        trop[i, :, 0, :] = tropical30_modelo(m, meses)

    base = np.concatenate([cajas, trop], axis=2)          # nino34, nino12, trop30
    mensual = con_relativas(base, 2, ["nino34", "nino12", "trop30"])
    anios, est = c4.series_estacionales(mensual, meses)
    tos = np.stack([est[e] for e in c4.ESTACIONES], axis=3)  # (number, esc, var, est, anio)

    # ERSSTv5
    obs = [c2.box_series(c2.obs_path(), c2.BOXES[k], "sst", weighted=c2.WEIGHTED[k])
           for k in ("nino34", "nino12")]
    obs.append(c2.box_series(c2.obs_path(), c4.TROPICAL30, "sst", weighted=True))
    obs = [o.drop_vars([v for v in o.coords if v != "time"]) for o in obs]
    t_obs = pd.DatetimeIndex(obs[0].time.values)
    mens_obs = con_relativas(np.stack([o.values for o in obs])[None], 1, ["nino34", "nino12", "trop30"])[0]
    anios_obs, est_obs = c4.series_estacionales(mens_obs, t_obs)
    tos_obs = np.stack([est_obs[e] for e in c4.ESTACIONES], axis=1)  # (var, est, anio)

    ds = xr.Dataset(
        {"tos": (("number", "escenario", "variable", "estacion", "anio"), tos.astype("float32")),
         "tos_obs": (("variable", "estacion", "anio_obs"), tos_obs.astype("float32"))},
        coords={"number": numbers, "escenario": c4.ESCENARIOS, "variable": c4.VARIABLES_SERIE,
                "estacion": list(c4.ESTACIONES), "anio": anios, "anio_obs": anios_obs,
                "model": ("number", models), "seleccionado": ("number", ds3.seleccionado.values)})
    ds.tos.attrs = {"units": "degC", "long_name": "TSM media anual o trimestral (historical + escenario)"}
    ds.tos_obs.attrs = {"units": "degC", "long_name": "TSM media anual o trimestral, ERSSTv5"}
    ds.attrs["descripcion"] = (
        "nino34 5S-5N 170W-120W, nino12 10S-0 90W-80W (promedio simple); trop30 30S-30N todas "
        "las longitudes (ponderado por cos(lat)); rel34/rel12 = caja - trop30. DJF asignado al "
        "anio de enero; NaN si falta algun mes.")
    out = c4.E4_DIR / f"series_estacionales_{c4.SERIE[0]}-{c4.SERIE[1]}.nc"
    ds.to_netcdf(out)

    # Control: anios sin dato dentro del ajuste, por modelo del grupo principal
    sub = ds.tos.sel(number=c4.modelos_grupo(), anio=slice(*c4.AJUSTE), variable="nino34")
    faltan = int(sub.isnull().sum("anio").max())
    print(f"Listo: {out}\n  modelos 1850-2100: {ds.sizes['number']}; ERSSTv5 "
          f"{int(anios_obs[0])}-{int(anios_obs[-1])}; max anios sin dato en "
          f"{c4.AJUSTE[0]}-{c4.AJUSTE[1]} (grupo {c4.GRUPO}): {faltan}", file=sys.stderr)


if __name__ == "__main__":
    main()
