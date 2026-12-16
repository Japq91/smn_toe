#!/usr/bin/env python3
"""Paso r03 del calculo de E4: particion de la incertidumbre de la TSM
proyectada en sus tres fuentes (metodo M1: Hawkins y Sutton 2009, con
las modificaciones de Szabo y Szepszo 2016), con los 15 modelos de E2 y
los tres escenarios, para cada variable (nino34, nino12, rel34, rel12),
estacion (anual, DJF, MAM, JJA, SON) y referencia (1985-2014 y
1951-1980).

  V(t)  variabilidad interna: varianza de los residuos de todos los
        modelos y escenarios en los 30 anios previos a t, suavizada con
        una media movil de 10 anios (Ec. 12.3 modificada).
  M(t)  incertidumbre de modelo: media sobre escenarios de la varianza
        entre modelos de Delta T (Ec. 12.4).
  S(t)  incertidumbre de escenario: varianza entre escenarios de la
        media multimodelo de Delta T (Ec. 12.5).
  T(t) = V + M + S, G(t) = media de Delta T, STN = G / sqrt(T),
  GV = |G| / sqrt(V) (lo que el TOE compara con kappa).

Ruido observado (unica prueba de sensibilidad del E4): E2 mostro que los
modelos subestiman la variabilidad de Nino 1+2. Se compara la varianza
del residuo de ERSSTv5 con la de los modelos, ambas con el polinomio
ajustado en 1951-2025 (residuo_corto de r02), y se reescala V(t) por esa
razon: V_corr(t) = V(t) * V_obs / V_modelos. Asi se conserva la
evolucion temporal de V que dan los modelos, pero con el nivel
observado.

Salidas (data/processed/e4/):
  particion.csv          referencia, variable, estacion, anio, G, V, M, S,
                         T, fV, fM, fS, STN, GV, V_corr, GV_corr
  senal_escenarios.csv   referencia, variable, estacion, escenario, anio,
                         G_esc (media), mediana, p10, p90, minimo, maximo,
                         n_modelos  (de Delta T entre los 15 modelos)
  ruido_obs.csv          variable, estacion, number ('conjunto' o M..),
                         V_obs, V_mod, razon (V_obs / V_mod)
  ruido_modelos.nc       V_modelo(variable, estacion, number, anio):
                         V(t) de cada modelo (sus tres escenarios), y
                         V_conjunto(variable, estacion, anio), para r04.

Uso: python3 scripts_e4/r03_particion.py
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
    ds = xr.open_dataset(c4.requiere(c4.E4_DIR / f"senal_residuo_{c4.AJUSTE[0]}-{c4.AJUSTE[1]}.nc", "r02"))
    grupo = c4.modelos_grupo()
    ds = ds.sel(number=grupo)
    anios = ds.anio.values

    filas, filas_esc, filas_obs = [], [], []
    v_mod = np.full((len(c4.VARIABLES), len(c4.ESTACIONES), len(grupo), len(anios)), np.nan)
    v_conj = np.full((len(c4.VARIABLES), len(c4.ESTACIONES), len(anios)), np.nan)

    for iv, var in enumerate(c4.VARIABLES):
        for ie, est in enumerate(c4.ESTACIONES):
            sel = dict(variable=var, estacion=est)
            res = ds.residuo.sel(**sel).values               # (m, s, t)
            v = c4.varianza_interna(anios, res)
            v_conj[iv, ie] = v
            for im in range(len(grupo)):
                v_mod[iv, ie, im] = c4.varianza_interna(anios, res[im])

            # ruido observado frente al de los modelos (AJUSTE[0]-OBS_FIN)
            r_obs = ds.residuo_obs.sel(**sel).values
            r_c = ds.residuo_corto.sel(**sel).values         # (m, s, t_corto)
            v_obs = float(np.nanvar(r_obs, ddof=c4.DDOF_V))
            v_m_all = float(np.nanvar(r_c, ddof=c4.DDOF_V))
            razon = v_obs / v_m_all
            filas_obs.append(dict(variable=var, estacion=est, number="conjunto",
                                  V_obs=v_obs, V_mod=v_m_all, razon=razon))
            for im, n in enumerate(grupo):
                vm = float(np.nanvar(r_c[im], ddof=c4.DDOF_V))
                filas_obs.append(dict(variable=var, estacion=est, number=n,
                                      V_obs=v_obs, V_mod=vm, razon=v_obs / vm))

            for ref in c4.REFERENCIAS:
                d = ds.delta.sel(referencia=ref, **sel).values  # (m, s, t)
                p = c4.particion(d, v)
                v_corr = v * razon
                tabla = pd.DataFrame({"referencia": ref, "variable": var, "estacion": est,
                                      "anio": anios, **p, "V_corr": v_corr,
                                      "GV_corr": np.abs(p["G"]) / np.sqrt(v_corr)})
                filas.append(tabla)
                for js, esc in enumerate(ds.escenario.values):
                    de = d[:, js, :]
                    filas_esc.append(pd.DataFrame({
                        "referencia": ref, "variable": var, "estacion": est, "escenario": esc,
                        "anio": anios, "G_esc": np.nanmean(de, axis=0),
                        "mediana": np.nanmedian(de, axis=0),
                        "p10": np.nanpercentile(de, 10, axis=0), "p90": np.nanpercentile(de, 90, axis=0),
                        "minimo": np.nanmin(de, axis=0), "maximo": np.nanmax(de, axis=0),
                        "n_modelos": np.isfinite(de).sum(axis=0)}))

    part = pd.concat(filas, ignore_index=True)
    part.to_csv(c4.E4_DIR / "particion.csv", index=False, float_format="%.5g")
    pd.concat(filas_esc, ignore_index=True).to_csv(c4.E4_DIR / "senal_escenarios.csv", index=False,
                                                   float_format="%.5g")
    obs = pd.DataFrame(filas_obs)
    obs.to_csv(c4.E4_DIR / "ruido_obs.csv", index=False, float_format="%.5g")
    xr.Dataset(
        {"V_modelo": (("variable", "estacion", "number", "anio"), v_mod),
         "V_conjunto": (("variable", "estacion", "anio"), v_conj)},
        coords={"variable": c4.VARIABLES, "estacion": list(c4.ESTACIONES), "number": grupo,
                "anio": anios}).to_netcdf(c4.E4_DIR / "ruido_modelos.nc")

    # Resumen en consola
    print(f"Listo: particion.csv, senal_escenarios.csv, ruido_obs.csv, ruido_modelos.nc "
          f"(grupo {c4.GRUPO}, {len(grupo)} modelos)", file=sys.stderr)
    p = part[(part.referencia == c4.REF_PRINCIPAL) & (part.estacion == "anual")]
    for anio in (2030, 2050, 2090):
        q = p[p.anio == anio].set_index("variable")[["G", "fV", "fM", "fS", "STN", "GV"]]
        print(f"  {anio} (anual, ref {c4.REF_PRINCIPAL}):\n{q.round(2).to_string()}", file=sys.stderr)
    q = obs[obs.number == "conjunto"].pivot(index="variable", columns="estacion", values="razon")
    print(f"  V_obs / V_modelos ({c4.AJUSTE[0]}-{c4.OBS_FIN}):\n{q.round(2).to_string()}", file=sys.stderr)


if __name__ == "__main__":
    main()
