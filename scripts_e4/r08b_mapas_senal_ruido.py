#!/usr/bin/env python3
"""Paso r08b del calculo de E4: mapas de la senal y del ruido del metodo
M1 por punto de grilla, los "controles" del TOE en la Fig. 4c-d de
Gopika et al. (2024).

Repite, solo para la TSM anual, la parte M1 de r08 (mismo polinomio de
4.o orden en 1951-2098, mismas funciones de common_e4) y guarda los
campos que r08 no guarda:
  ruido   sqrt(V(t)) del conjunto (residuos de los 15 modelos y los 3
          escenarios, 30 anios previos, suavizado de 10) en ANIOS_RUIDO;
  senal   G(t) = media de Delta T de los 15 modelos y los 3 escenarios
          (ref. 1951-1980) en ANIOS_SENAL, y la media por escenario.
El ruido observado es ruido * sqrt(razon_ruido_obs) de r08 (no se
guarda aparte). Rapido (~5 min): no calcula ToD ni TOE por modelo.

Entrada: masked/ (modelos), series_estacionales_*.nc (r01)
Salida:  data/processed/e4/mapas_senal_ruido.nc
  ruido(anio_ruido, lat, lon)                       degC
  senal(anio_senal, lat, lon)                        degC, 3 escenarios
  senal_escenario(escenario, anio_senal, lat, lon)  degC
  (NaN donde alguno de los 15 modelos no tiene mar.)

Uso: python3 scripts_e4/r08b_mapas_senal_ruido.py
"""
import sys
import time
from pathlib import Path

import numpy as np
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_e4 as c4  # noqa: E402

c2 = c4.c2
ANIOS_RUIDO = (2025, 2098)
ANIOS_SENAL = (2050, 2098)


def main():
    c4.silenciar_nan()
    t0 = time.time()
    r01 = xr.open_dataset(c4.requiere(c4.E4_DIR / f"series_estacionales_{c4.SERIE[0]}-{c4.SERIE[1]}.nc", "r01"))
    grupo = c4.modelos_grupo()
    escs = list(c4.ESCENARIOS)
    y0, y1 = c4.AJUSTE
    anios_fit = np.arange(y0, y1 + 1)
    ref = c4.REFERENCIAS[c4.REF_PRINCIPAL]

    g0 = xr.open_dataset(c2.model_path(str(r01.model.sel(number=grupo[0]).values), "historical"))
    lat, lon = g0.lat.values, g0.lon.values
    P = lat.size * lon.size
    nt = anios_fit.size
    s1 = np.zeros((P, nt)); s2 = np.zeros((P, nt)); cnt = np.zeros((P, nt))
    suma_d = np.zeros((len(escs), P, nt))
    n_mar = np.zeros(P)

    for n in grupo:
        modelo = str(r01.model.sel(number=n).values)
        mar = np.ones(P, bool)
        for js, esc in enumerate(escs):
            anios, X, _, _ = c4.campo_estacional(
                [c2.model_path(modelo, "historical"), c2.model_path(modelo, esc)], "tos", c4.SERIE[0], c4.SERIE[1])
            mf = (anios >= y0) & (anios <= y1)
            aj, res = c4.ajuste_polinomial(anios_fit, X[0][..., mf])        # anual
            dl = c4.delta_referencia(anios_fit, aj, ref)
            fr = np.isfinite(res)
            r0 = np.where(fr, res, 0.0)
            s1 += r0; s2 += r0 * r0; cnt += fr
            suma_d[js] += np.where(np.isfinite(dl), dl, 0.0)
            mar &= np.isfinite(dl).all(axis=-1)
        n_mar += mar
        print(f"  {n} {modelo} ({time.time() - t0:.0f} s)", file=sys.stderr)

    comun = n_mar >= len(grupo)
    V = c4.varianza_interna_acumulada(s1, s2, cnt)                        # (P, t)
    media_esc = suma_d / len(grupo)                                       # (esc, P, t)
    G = media_esc.mean(axis=0)
    ir = [int(np.where(anios_fit == a)[0][0]) for a in ANIOS_RUIDO]
    js = [int(np.where(anios_fit == a)[0][0]) for a in ANIOS_SENAL]
    shp = (lat.size, lon.size)
    R = lambda a: np.where(comun, a, np.nan).reshape(a.shape[:-1] + shp).astype("float32")  # noqa: E731
    out = xr.Dataset(
        {"ruido": (("anio_ruido", "lat", "lon"), R(np.sqrt(V[:, ir]).T)),
         "senal": (("anio_senal", "lat", "lon"), R(G[:, js].T)),
         "senal_escenario": (("escenario", "anio_senal", "lat", "lon"),
                             R(np.moveaxis(media_esc[:, :, js], 1, -1)))},
        coords={"anio_ruido": list(ANIOS_RUIDO), "anio_senal": list(ANIOS_SENAL), "escenario": escs,
                "lat": lat, "lon": lon})
    out.ruido.attrs = {"units": "degC", "long_name": "sqrt(V), variabilidad interna del conjunto, TSM anual"}
    out.senal.attrs = {"units": "degC", "long_name": f"G, media de 15 modelos y 3 escenarios, ref {c4.REF_PRINCIPAL}"}
    out.attrs["descripcion"] = ("Senal G y ruido sqrt(V) del metodo M1 (Szabo y Szepszo 2016) por punto de grilla, "
                                "TSM anual, ajuste 1951-2098. Ver r08b_mapas_senal_ruido.py.")
    path = c4.E4_DIR / "mapas_senal_ruido.nc"
    out.to_netcdf(path, encoding={v: {"zlib": True, "complevel": 4} for v in out.data_vars})
    print(f"Listo: {path} ({time.time() - t0:.0f} s); puntos con los 15 modelos: {int(comun.sum())}", file=sys.stderr)
    for a in ANIOS_RUIDO:
        print(f"  ruido {a}: mediana {float(out.ruido.sel(anio_ruido=a).median()):.2f} degC", file=sys.stderr)
    print(f"  senal {ANIOS_SENAL[-1]}: mediana {float(out.senal.sel(anio_senal=ANIOS_SENAL[-1]).median()):.2f} degC",
          file=sys.stderr)


if __name__ == "__main__":
    main()
