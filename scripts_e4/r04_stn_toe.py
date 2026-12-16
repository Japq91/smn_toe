#!/usr/bin/env python3
"""Paso r04 del calculo de E4: tiempo de emergencia (TOE) del metodo M1.

TOE = primer anio en que |G(t)| / sqrt(V(t)) > kappa (Szabo y Szepszo
2016, Ec. 12.9), con kappa = 1 (el de Szabo) y 2 (Hawkins y Sutton 2012).
Se guardan dos anios:
  toe_primero    el primer cruce: la definicion literal de Szabo y el
                 que se reporta (common_e4.TOE_COLUMNA);
  toe_sostenido  el primer anio desde el cual el cociente ya no vuelve a
                 bajar de kappa hasta 2098 (control; coincide casi
                 siempre con el primero).
NaN = no emerge antes de 2098 (fin del periodo comun).

Se calcula en dos niveles:
  1. Conjunto (como Szabo): senal G(t) = media de los 15 modelos y los
     tres escenarios ('todos'), y tambien la media de los 15 en cada
     escenario; ruido V(t) del conjunto.
  2. Por modelo (como Hawkins y Sutton 2012): Delta T de cada modelo y
     escenario frente al V(t) de ese mismo modelo. La dispersion entre
     modelos es la incertidumbre del propio TOE.
Cada uno con ruido de los modelos ('modelos') y con el ruido reescalado
al nivel de ERSSTv5 ('obs', ver r03), y con las dos referencias.

Salidas (data/processed/e4/):
  toe_conjunto.csv   referencia, variable, estacion, escenario, ruido,
                     kappa, toe_primero, toe_sostenido
  toe_por_modelo.csv referencia, variable, estacion, escenario, ruido,
                     kappa, number, modelo, toe_primero, toe_sostenido

Uso: python3 scripts_e4/r04_stn_toe.py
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
    part = pd.read_csv(c4.requiere(c4.E4_DIR / "particion.csv", "r03"))
    esc = pd.read_csv(c4.E4_DIR / "senal_escenarios.csv")
    obs = pd.read_csv(c4.E4_DIR / "ruido_obs.csv")
    vm = xr.open_dataset(c4.E4_DIR / "ruido_modelos.nc")
    sr = xr.open_dataset(c4.E4_DIR / f"senal_residuo_{c4.AJUSTE[0]}-{c4.AJUSTE[1]}.nc")
    grupo = c4.modelos_grupo()
    sr = sr.sel(number=grupo)
    anios = sr.anio.values
    modelo_de = dict(zip(sr.number.values, sr.model.values))

    conj, pormod = [], []
    for ref in c4.REFERENCIAS:
        for var in c4.VARIABLES:
            for est in c4.ESTACIONES:
                p = part[(part.referencia == ref) & (part.variable == var) & (part.estacion == est)]
                p = p.set_index("anio").reindex(anios)
                ruidos = {"modelos": p["V"].values, "obs": p["V_corr"].values}
                senales = {"todos": p["G"].values}
                e = esc[(esc.referencia == ref) & (esc.variable == var) & (esc.estacion == est)]
                for s, g in e.groupby("escenario"):
                    senales[s] = g.set_index("anio").reindex(anios)["G_esc"].values
                for nombre_s, g in senales.items():
                    for nombre_r, v in ruidos.items():
                        for k in c4.KAPPAS:
                            t1, t2 = c4.toe(anios, g, v, k)
                            conj.append(dict(referencia=ref, variable=var, estacion=est,
                                             escenario=nombre_s, ruido=nombre_r, kappa=k,
                                             toe_primero=t1, toe_sostenido=t2))

                # por modelo
                d = sr.delta.sel(referencia=ref, variable=var, estacion=est)
                o = obs[(obs.variable == var) & (obs.estacion == est)].set_index("number")
                for n in grupo:
                    v_m = vm.V_modelo.sel(variable=var, estacion=est, number=n).values
                    ruidos_m = {"modelos": v_m, "obs": v_m * o.loc[n, "razon"]}
                    for s in sr.escenario.values:
                        dm = d.sel(number=n, escenario=s).values
                        for nombre_r, v in ruidos_m.items():
                            for k in c4.KAPPAS:
                                t1, t2 = c4.toe(anios, dm, v, k)
                                pormod.append(dict(referencia=ref, variable=var, estacion=est,
                                                   escenario=s, ruido=nombre_r, kappa=k, number=n,
                                                   modelo=modelo_de[n], toe_primero=t1,
                                                   toe_sostenido=t2))

    conj = pd.DataFrame(conj)
    pormod = pd.DataFrame(pormod)
    conj.to_csv(c4.E4_DIR / "toe_conjunto.csv", index=False)
    pormod.to_csv(c4.E4_DIR / "toe_por_modelo.csv", index=False)

    print("Listo: toe_conjunto.csv, toe_por_modelo.csv", file=sys.stderr)
    q = conj[(conj.estacion == "anual") & (conj.escenario == "todos")]
    q = q.pivot_table(index=["variable", "ruido"], columns=["referencia", "kappa"], values=c4.TOE_COLUMNA)
    print(f"  TOE ({c4.TOE_COLUMNA}) del conjunto (anual, media de los 3 escenarios):", file=sys.stderr)
    print(q.to_string(float_format=lambda x: f"{x:.0f}"), file=sys.stderr)
    q = pormod[(pormod.estacion == "anual") & (pormod.referencia == c4.REF_PRINCIPAL) & (pormod.kappa == 1)]
    r = q.groupby(["variable", "escenario", "ruido"])[c4.TOE_COLUMNA].agg(
        mediana="median", p10=lambda x: x.quantile(0.1), p90=lambda x: x.quantile(0.9),
        no_emerge=lambda x: int(x.isna().sum()))
    print(f"  TOE por modelo (anual, ref {c4.REF_PRINCIPAL}, kappa=1):", file=sys.stderr)
    print(r.to_string(float_format=lambda x: f"{x:.0f}"), file=sys.stderr)


if __name__ == "__main__":
    main()
