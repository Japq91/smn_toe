#!/usr/bin/env python3
"""Paso r02 del calculo de E4: senal y ruido de cada serie (metodo M1,
Szabo y Szepszo 2016, Ec. 12.1).

Para cada modelo, escenario, variable y estacion se ajusta un polinomio
de 4.o orden a la serie anual (o trimestral) de 1951-2098 (el periodo
de Szabo y Szepszo):

    X(t) = ajuste(t) + residuo(t)
    Delta T(t) = ajuste(t) - media del ajuste en la referencia

El ajuste es la respuesta forzada (senal) y el residuo la variabilidad
interna (ruido). Delta T se calcula con las dos referencias
(1985-2014, principal, y 1951-1980): el ajuste y el residuo no dependen
de la referencia.

Ademas, para comparar el ruido de los modelos con el observado (r03),
se ajusta el mismo polinomio en 1951-2025 a los modelos y a ERSSTv5: un
polinomio de 4.o orden sobre 75 anios absorbe mas variabilidad de baja
frecuencia que sobre 150, de modo que la comparacion justa es con el
mismo periodo.

Salida: data/processed/e4/senal_residuo_1951-2098.nc
  ajuste, residuo (number, escenario, variable, estacion, anio)   1951-2098
  delta (referencia, number, escenario, variable, estacion, anio)
  residuo_corto (number, escenario, variable, estacion, anio_corto) 1951-2025
  ajuste_obs, residuo_obs (variable, estacion, anio_corto)          ERSSTv5
  variable en {nino34, nino12, rel34, rel12} (los 40 modelos).

Uso: python3 scripts_e4/r02_ajuste_polinomial.py
"""
import sys
from pathlib import Path

import numpy as np
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_e4 as c4  # noqa: E402


def main():
    entrada = c4.requiere(c4.E4_DIR / f"series_estacionales_{c4.SERIE[0]}-{c4.SERIE[1]}.nc", "r01")
    ds = xr.open_dataset(entrada)
    c4.verificar_comun(ds.tos, c4.modelos_grupo())
    y0, y1 = c4.AJUSTE
    corto = (y0, c4.OBS_FIN)

    x = ds.tos.sel(variable=c4.VARIABLES, anio=slice(y0, y1))
    anios = x.anio.values
    aj, res = c4.ajuste_polinomial(anios, x.values)
    deltas = np.stack([c4.delta_referencia(anios, aj, r) for r in c4.REFERENCIAS.values()])

    xc = ds.tos.sel(variable=c4.VARIABLES, anio=slice(*corto))
    anios_c = xc.anio.values
    _, res_c = c4.ajuste_polinomial(anios_c, xc.values)

    xo = ds.tos_obs.sel(variable=c4.VARIABLES, anio_obs=slice(*corto))
    if xo.sizes["anio_obs"] != len(anios_c):
        sys.exit("ERSSTv5 no cubre AJUSTE[0]-OBS_FIN completo.")
    aj_o, res_o = c4.ajuste_polinomial(anios_c, xo.values)

    dims = ("number", "escenario", "variable", "estacion", "anio")
    dims_c = dims[:-1] + ("anio_corto",)
    out = xr.Dataset(
        {"ajuste": (dims, aj.astype("float32")),
         "residuo": (dims, res.astype("float32")),
         "delta": (("referencia",) + dims, deltas.astype("float32")),
         "residuo_corto": (dims_c, res_c.astype("float32")),
         "ajuste_obs": (("variable", "estacion", "anio_corto"), aj_o.astype("float32")),
         "residuo_obs": (("variable", "estacion", "anio_corto"), res_o.astype("float32"))},
        coords={"referencia": list(c4.REFERENCIAS), "number": ds.number.values,
                "escenario": ds.escenario.values, "variable": c4.VARIABLES,
                "estacion": ds.estacion.values, "anio": anios, "anio_corto": anios_c,
                "model": ("number", ds.model.values), "seleccionado": ("number", ds.seleccionado.values)})
    out.attrs["descripcion"] = (
        f"Polinomio de grado {c4.GRADO} ajustado en {y0}-{y1} (ajuste/residuo/delta) y en "
        f"{corto[0]}-{corto[1]} (residuo_corto de los modelos y ajuste/residuo de ERSSTv5). "
        "delta = ajuste - media del ajuste en la referencia.")
    path = c4.E4_DIR / f"senal_residuo_{y0}-{y1}.nc"
    out.to_netcdf(path)

    # Controles: residuo de media ~0 y sin series vacias en el grupo principal
    g = out.sel(number=c4.modelos_grupo())
    vacias = int((g.ajuste.isnull().all("anio")).sum())
    media_res = float(np.abs(g.residuo.mean("anio")).max())
    d = g.delta.sel(referencia=c4.REF_PRINCIPAL, estacion="anual", anio=c4.AJUSTE[1])
    print(f"Listo: {path}\n  series sin ajuste (grupo {c4.GRUPO}): {vacias}; max |media del residuo|: "
          f"{media_res:.2e} degC", file=sys.stderr)
    print(f"  Delta T {c4.AJUSTE[1]} (ref {c4.REF_PRINCIPAL}, anual), mediana de los 15 [degC]:", file=sys.stderr)
    print(d.median("number").to_pandas().round(2).to_string(), file=sys.stderr)


if __name__ == "__main__":
    main()
