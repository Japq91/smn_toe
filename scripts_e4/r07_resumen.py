#!/usr/bin/env python3
"""Paso r07 del calculo de E4: tablas resumen para el informe y la
presentacion, a partir de r03-r06. No calcula nada nuevo del metodo:
solo resume.

Convencion para "no emerge / no detectado antes de 2098" (NaN en r04 y
r05): en medianas y percentiles entre modelos se trata como un anio
POSTERIOR a 2098 (censura a la derecha), no se descarta. Si el
percentil cae en esa zona se reporta NaN y la columna *_txt dice
f">{c4.AJUSTE[1]}". Descartar los NaN daria, por ejemplo, una mediana de 2047 con
14 de 15 modelos sin emerger.

Salidas (data/processed/e4/):
  resumen_particion.csv      G, fracciones V/M/S, STN y |G|/sqrt(V) en
                             2030, 2050, 2070 y 2090; y los anios en que
                             M supera a V y S supera a M.
  resumen_toe_conjunto.csv   TOE del conjunto (r04, TOE_COLUMNA), ancho.
  resumen_toe_rango.csv      TOE del conjunto presentado como rango:
                             ruido de los modelos (Szabo literal) y ruido
                             observado (V reescalado a ERSSTv5), con el
                             texto "2023-2031" que usan informe y figuras.
  resumen_toe_modelos.csv    TOE por modelo: mediana, p10, p90, cuantos
                             emergen antes de 2098 y cuantos ya en 2025.
  resumen_tod.csv            ToD de los 45 pares modelo-escenario y de
                             ERSSTv5 (regresion desde 1921 y desde 1960).
  contraste_metodos.csv      M1 (kappa=1) frente a ToD, por modelo y
                             escenario, y su diferencia.
  hipotesis_nino12_nino34.csv  prueba de la hipotesis de E1 (Nino 1+2
                             emerge despues que Nino 3.4): diferencia
                             pareada por modelo, conteo y Wilcoxon.

Uso: python3 scripts_e4/r07_resumen.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_e4 as c4  # noqa: E402

ANIOS_CLAVE = (2030, 2050, 2070, 2090)
CENSURA = 9999.0


def pct_censurado(x, q):
    v = np.where(np.isfinite(x), x, CENSURA)
    r = float(np.percentile(v, q, method="nearest"))  # un anio realmente observado
    return (np.nan, f">{c4.AJUSTE[1]}") if r >= CENSURA else (r, f"{r:.0f}")


def resumen_anios(x, pre=""):
    x = np.asarray(x, dtype=float)
    out = {}
    for nombre, q in (("mediana", 50), ("p10", 10), ("p90", 90)):
        out[pre + nombre], out[pre + nombre + "_txt"] = pct_censurado(x, q)
    out[pre + "n"] = int(x.size)
    out[pre + "n_emerge"] = int(np.isfinite(x).sum())
    out[pre + "n_ya_2025"] = int((x <= c4.OBS_FIN).sum())
    return out


def anio_cruce(anios, a, b):
    """Primer anio desde el cual a > b de forma sostenida."""
    cumple = np.where(np.isfinite(a) & np.isfinite(b), a > b, np.nan)
    return c4.anio_sostenido(anios, cumple)


def main():
    c4.silenciar_nan()
    d = c4.E4_DIR
    part = pd.read_csv(c4.requiere(d / "particion.csv", "r03"))
    tc = pd.read_csv(c4.requiere(d / "toe_conjunto.csv", "r04"))
    tm = pd.read_csv(d / "toe_por_modelo.csv")
    tod = pd.read_csv(c4.requiere(d / "tod.csv", "r05"))

    # 1. particion
    filas = []
    for (ref, var, est), g in part.groupby(["referencia", "variable", "estacion"], sort=False):
        g = g.set_index("anio")
        base = dict(referencia=ref, variable=var, estacion=est,
                    anio_M_supera_V=anio_cruce(g.index.values, g.M.values, g.V.values),
                    anio_S_supera_M=anio_cruce(g.index.values, g.S.values, g.M.values))
        for a in ANIOS_CLAVE:
            r = g.loc[a]
            filas.append({**base, "anio": a, **{k: r[k] for k in
                                                 ("G", "fV", "fM", "fS", "STN", "GV", "GV_corr")}})
    pd.DataFrame(filas).to_csv(d / "resumen_particion.csv", index=False, float_format="%.4g")

    # 2. TOE del conjunto (TOE_COLUMNA), ancho
    w = tc.pivot_table(index=["variable", "estacion", "escenario"],
                       columns=["referencia", "ruido", "kappa"], values=c4.TOE_COLUMNA, dropna=False)
    w.columns = [f"ref{r}_{n}_k{k}" for r, n, k in w.columns]
    w.reset_index().to_csv(d / "resumen_toe_conjunto.csv", index=False, float_format="%.0f")

    # 2b. TOE del conjunto como rango (ruido de los modelos / observado)
    filas = []
    claves = ["referencia", "variable", "estacion", "escenario", "kappa"]
    for keys, g in tc.groupby(claves, sort=False):
        g = g.set_index("ruido")[c4.TOE_COLUMNA]
        tm_, to_ = g.get("modelos", np.nan), g.get("obs", np.nan)
        txt = lambda x: f">{c4.AJUSTE[1]}" if np.isnan(x) else f"{x:.0f}"  # noqa: E731
        vals = [x if np.isfinite(x) else CENSURA for x in (tm_, to_)]
        lo, hi = min(vals), max(vals)
        rango = txt(np.nan if lo >= CENSURA else lo) if lo == hi else \
            f"{txt(np.nan if lo >= CENSURA else lo)}-{txt(np.nan if hi >= CENSURA else hi)}"
        filas.append({**dict(zip(claves, keys)), "toe_ruido_modelos": tm_, "toe_ruido_obs": to_,
                      "toe_min": np.nan if lo >= CENSURA else lo, "toe_max": np.nan if hi >= CENSURA else hi,
                      "rango_txt": rango, "par_txt": f"{txt(tm_)} / {txt(to_)}",
                      "obs_retrasa_anios": to_ - tm_})
    pd.DataFrame(filas).to_csv(d / "resumen_toe_rango.csv", index=False, float_format="%.0f")

    # 3. TOE por modelo
    filas = []
    for keys, g in tm.groupby(["referencia", "variable", "estacion", "escenario", "ruido", "kappa"]):
        filas.append({**dict(zip(["referencia", "variable", "estacion", "escenario", "ruido", "kappa"], keys)),
                      **resumen_anios(g[c4.TOE_COLUMNA].values)})
    pd.DataFrame(filas).to_csv(d / "resumen_toe_modelos.csv", index=False, float_format="%.0f")

    # 4. ToD
    filas = []
    m = tod[tod.fuente == "modelo"]
    o = tod[tod.fuente == "obs"].set_index(["variable", "estacion"])
    for (var, est), g in m.groupby(["variable", "estacion"], sort=False):
        r = dict(variable=var, estacion=est, **resumen_anios(g.tod.values))
        r["n_detecta_con_datos_a_2025"] = int(g.tod_2025.notna().sum())
        r["tod_ERSSTv5"] = o.loc[(var, est), "tod"]
        r["tod_ERSSTv5_txt"] = "no detectado" if np.isnan(r["tod_ERSSTv5"]) else f"{r['tod_ERSSTv5']:.0f}"
        r["p_ERSSTv5_2025"] = o.loc[(var, est), "p_fin"]
        t60 = o.loc[(var, est), "tod_ini1960"]
        r["tod_ERSSTv5_ini1960"] = t60
        r["tod_ERSSTv5_ini1960_txt"] = "no detectado" if np.isnan(t60) else f"{t60:.0f}"
        r["p_ERSSTv5_2025_ini1960"] = o.loc[(var, est), "p_fin_ini1960"]
        filas.append(r)
    pd.DataFrame(filas).to_csv(d / "resumen_tod.csv", index=False, float_format="%.4g")

    # 5. contraste M1 (kappa=1, ref principal, ruido de los modelos) frente a ToD
    t1 = tm[(tm.referencia == c4.REF_PRINCIPAL) & (tm.ruido == "modelos") & (tm.kappa == 1)]
    t1 = t1.set_index(["number", "escenario", "variable", "estacion"])[c4.TOE_COLUMNA].rename("toe_m1")
    td = m.set_index(["number", "escenario", "variable", "estacion"]).tod.rename("tod")
    con = pd.concat([t1, td], axis=1).reset_index()
    con["dif_m1_menos_tod"] = con.toe_m1 - con.tod
    con.to_csv(d / "contraste_metodos.csv", index=False, float_format="%.0f")

    # 6. hipotesis de E1: Nino 1+2 emerge despues que Nino 3.4
    filas = []
    fuentes = {("M1", ref, ruido, k): tm[(tm.referencia == ref) & (tm.ruido == ruido) & (tm.kappa == k)]
               for ref in c4.REFERENCIAS for ruido in ("modelos", "obs") for k in c4.KAPPAS}
    fuentes[("ToD", "-", "-", "-")] = m.rename(columns={"tod": c4.TOE_COLUMNA})
    for (metodo, ref, ruido, k), t in fuentes.items():
        for est in c4.ESTACIONES:
            for esc in list(c4.ESCENARIOS) + ["todos"]:
                q = t[t.estacion == est] if esc == "todos" else t[(t.estacion == est) & (t.escenario == esc)]
                p = q.pivot_table(index=["number", "escenario"], columns="variable",
                                  values=c4.TOE_COLUMNA, dropna=False)
                a12 = p["nino12"].fillna(CENSURA).values
                a34 = p["nino34"].fillna(CENSURA).values
                dif = a12 - a34
                pw = stats.wilcoxon(dif).pvalue if np.any(dif != 0) else 1.0
                filas.append(dict(metodo=metodo, referencia=ref, ruido=ruido, kappa=k, estacion=est,
                                  escenario=esc, n_pares=len(dif),
                                  n_nino12_despues=int((dif > 0).sum()), n_iguales=int((dif == 0).sum()),
                                  n_nino12_antes=int((dif < 0).sum()),
                                  mediana_dif_anios=float(np.median(dif)), p_wilcoxon=pw))
    hip = pd.DataFrame(filas)
    hip.to_csv(d / "hipotesis_nino12_nino34.csv", index=False, float_format="%.4g")

    # consola
    print("Listo: resumen_particion, resumen_toe_conjunto, resumen_toe_modelos, resumen_tod, "
          "contraste_metodos, hipotesis_nino12_nino34 (.csv)", file=sys.stderr)
    q = hip[(hip.estacion == "anual") & (hip.escenario == "todos")]
    print("  Hipotesis E1 (anual, 45 pares; dif = TOE Nino1+2 - TOE Nino3.4):", file=sys.stderr)
    print(q[["metodo", "referencia", "ruido", "kappa", "n_nino12_despues", "n_nino12_antes",
             "mediana_dif_anios", "p_wilcoxon"]].to_string(index=False, float_format=lambda x: f"{x:.3g}"),
          file=sys.stderr)
    q = pd.read_csv(d / "resumen_toe_rango.csv")
    q = q[(q.escenario == "todos") & q.variable.isin(["nino34", "nino12"]) & (q.estacion == "anual")]
    print("  TOE del conjunto como rango (anual; par = ruido modelos / ruido observado):", file=sys.stderr)
    print(q.pivot_table(index=["variable"], columns=["referencia", "kappa"], values="par_txt", aggfunc="first")
          .to_string(), file=sys.stderr)
    r = pd.read_csv(d / "resumen_tod.csv")
    print("  ToD (anual):", file=sys.stderr)
    print(r[r.estacion == "anual"][["variable", "mediana_txt", "p10_txt", "p90_txt", "n_emerge",
                                    "n_detecta_con_datos_a_2025", "tod_ERSSTv5_txt", "tod_ERSSTv5_ini1960_txt"]]
          .to_string(index=False), file=sys.stderr)
    c = con[con.estacion == "anual"].groupby("variable").dif_m1_menos_tod.median()
    print(f"  Mediana (TOE M1 kappa=1 - ToD), anual [anios]:\n{c.round(0).to_string()}", file=sys.stderr)


if __name__ == "__main__":
    main()
