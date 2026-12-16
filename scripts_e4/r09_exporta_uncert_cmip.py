#!/usr/bin/env python3
"""Paso r09 del calculo de E4: exporta la TSM de los modelos al formato
de entrada de uncert_cmip (github.com/Japq91/uncert_cmip), el proyecto
del equipo que calcula la particion de incertidumbre y el TOE por punto
de grilla (01_uncertainty.py). Asi los mapas de E4 se pueden reproducir
con ese codigo, y r08 se verifica contra el.

Formato (README de uncert_cmip, "Trimestres y anual"):
  <salida>/<tri>/<per>_<var>_<modelo>_ssp<XXX>.nc
  tri/per: djf/m1, mam/m4, jja/m7, son/m10, ann/ann
  un valor por anio (promedio del trimestre o del anio; DJF con el anio
  de enero), variable <var>(time, lat, lon) en degC, lat de sur a norte,
  lon en -180..180, time = <anio>-01-31 (como los archivos de ejemplo).

Contenido: historical + escenario concatenados, 1951-2098 (el periodo de
Szabo y Szepszo recortado al periodo comun de los 15 modelos, ver
common_e4.COMUN), los 15 modelos de E2 y los 3 escenarios, en todo el
dominio de masked/ (30S-30N, todas las longitudes; la tierra es NaN).
Todos los archivos tienen los mismos anios, como exige uncert_cmip (que
de otro modo corta todos al periodo comun). Con --todos (40 modelos) los
anios que un modelo no tenga quedan NaN.

Variable: 'tos' por defecto. uncert_cmip solo acepta pr, tas, tasmax y
tasmin: para correrlo con 'tos' hay que agregar 'tos' a temp_vars en
01_uncertainty.py (y a la lista de variables validas en 02_grafica.py y
00_procesa.sh), o exportar con --var=tas.

Salida: data/processed/e4/uncert_cmip/<tri>/... (225 archivos, ~0.4 GB;
no se versiona).

Uso: python3 scripts_e4/r09_exporta_uncert_cmip.py [--var=tos] [--todos]
     --todos: los 40 modelos en vez de los 15.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_e4 as c4  # noqa: E402

c2 = c4.c2
TRIMESTRES = {"anual": ("ann", "ann"), "DJF": ("djf", "m1"), "MAM": ("mam", "m4"),
              "JJA": ("jja", "m7"), "SON": ("son", "m10")}
SALIDA = c4.E4_DIR / "uncert_cmip"


def main():
    var = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--var=")), "tos")
    r01 = xr.open_dataset(c4.requiere(c4.E4_DIR / f"series_estacionales_{c4.SERIE[0]}-{c4.SERIE[1]}.nc", "r01"))
    numeros = r01.number.values.tolist() if "--todos" in sys.argv[1:] else c4.modelos_grupo()
    y0, y1 = c4.AJUSTE
    anios_out = np.arange(y0, y1 + 1)
    tiempo = pd.to_datetime([f"{a}-01-31" for a in anios_out])
    for tri, _ in TRIMESTRES.values():
        (SALIDA / tri).mkdir(parents=True, exist_ok=True)

    n_arch = 0
    for n in numeros:
        modelo = str(r01.model.sel(number=n).values)
        for esc in c4.ESCENARIOS:
            anios, X, lat, lon = c4.campo_estacional(
                [c2.model_path(modelo, "historical"), c2.model_path(modelo, esc)], "tos", c4.SERIE[0], c4.SERIE[1])
            m = (anios >= y0) & (anios <= y1)
            X = X[..., m].reshape(X.shape[0], lat.size, lon.size, m.sum())
            # lon 0..360 -> -180..180 ordenada; lat de sur a norte
            lon180 = np.where(lon > 180, lon - 360, lon)
            ol, ot = np.argsort(lon180), np.argsort(lat)
            X = X[:, ot][:, :, ol]
            for ie, est in enumerate(c4.ESTACIONES):
                tri, per = TRIMESTRES[est]
                da = xr.DataArray(np.moveaxis(X[ie], -1, 0).astype("float32"),
                                  dims=("time", "lat", "lon"),
                                  coords={"time": tiempo, "lat": lat[ot], "lon": lon180[ol]}, name=var)
                da.attrs = {"units": "degC", "long_name": f"TSM media {est}, historical + {esc}",
                            "source": f"smn_toe r09 ({modelo}, masked/ de E1)"}
                da.lat.attrs = {"standard_name": "latitude", "units": "degrees_north", "axis": "Y"}
                da.lon.attrs = {"standard_name": "longitude", "units": "degrees_east", "axis": "X"}
                ds = da.to_dataset()
                ds.attrs["nota"] = ("Anios sin dato del modelo = NaN en todo el campo (ver r09). "
                                    "DJF con el anio de enero.")
                path = SALIDA / tri / f"{per}_{var}_{modelo}_{esc}.nc"
                ds.to_netcdf(path, encoding={var: {"zlib": True, "complevel": 4, "_FillValue": np.nan},
                                             "time": {"units": "days since 1951-01-31", "calendar": "proleptic_gregorian"}})
                n_arch += 1
        print(f"  {n} {modelo}", file=sys.stderr)
    print(f"Listo: {n_arch} archivos en {SALIDA} (variable '{var}', {y0}-{y1})", file=sys.stderr)


if __name__ == "__main__":
    main()
