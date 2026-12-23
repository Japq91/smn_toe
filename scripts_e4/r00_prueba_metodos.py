#!/usr/bin/env python3
"""Paso r00 de E4: prueba de los metodos con series sinteticas, antes
de usarlos con los modelos. Ejecuta las MISMAS funciones de
common_e4.py que usan r01-r05 sobre datos con respuesta conocida:

  1. Trimestres: DJF toma diciembre del anio anterior; NaN si falta un mes.
  2. Ajuste polinomial: recupera exactamente un polinomio de 4.o orden.
  3. Particion: con senales conocidas (modelos con distinta sensibilidad,
     tres escenarios) mas ruido AR(1) de varianza conocida, V(t), M(t)
     y S(t) se recuperan con error acotado.
  4. TOE: con senal lineal y V constante, el anio coincide con el
     calculo analitico.
  5. ToD: (a) con senal = W(t) + ruido AR(1), detecta; (b) con ruido
     AR(1) puro (phi = 0.2 y 0.5), la tasa de falsas detecciones queda
     a lo sumo en el doble del 5 % nominal con el n_eff adoptado, y se
     compara con la formula r^2 literal de Gopika et al.

Termina con codigo 1 si alguna prueba falla: rune4.sh corta la
corrida, porque los pasos siguientes dependerian de un metodo roto.

Uso: python3 scripts_e4/r00_prueba_metodos.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_e4 as c4  # noqa: E402

RNG = np.random.default_rng(20261125)
FALLAS = []


def chequear(nombre, ok, detalle=""):
    print(f"  [{'OK ' if ok else 'FALLA'}] {nombre}" + (f" -- {detalle}" if detalle else ""))
    if not ok:
        FALLAS.append(nombre)


def ar1(n, phi, sigma, forma=()):
    """Ruido AR(1) estacionario de varianza sigma^2."""
    e = RNG.normal(0, sigma * np.sqrt(1 - phi ** 2), forma + (n,))
    x = np.empty_like(e)
    x[..., 0] = RNG.normal(0, sigma, forma)
    for t in range(1, n):
        x[..., t] = phi * x[..., t - 1] + e[..., t]
    return x


def prueba_trimestres():
    print("1. Trimestres")
    meses = pd.date_range("2000-01-01", "2002-12-01", freq="MS")
    v = np.array([m.month + 100 * (m.year - 2000) for m in meses], dtype=float)
    anios, est = c4.series_estacionales(v, meses)
    # DJF 2001 = dic 2000 (12) + ene 2001 (101) + feb 2001 (102)
    chequear("DJF usa diciembre del anio anterior",
             np.isclose(est["DJF"][1], (12 + 101 + 102) / 3), f"DJF2001={est['DJF'][1]:.2f}")
    chequear("DJF del primer anio es NaN", np.isnan(est["DJF"][0]))
    chequear("anual = media de 12 meses", np.isclose(est["anual"][0], 6.5))
    v2 = v.copy()
    v2[4] = np.nan  # mayo 2000
    _, est2 = c4.series_estacionales(v2, meses)
    chequear("mes faltante -> MAM y anual NaN", np.isnan(est2["MAM"][0]) and np.isnan(est2["anual"][0])
             and np.isfinite(est2["JJA"][0]))


def prueba_ajuste():
    print("2. Ajuste polinomial")
    anios = np.arange(1950, 2100)
    x = (anios - 2000) / 50.0
    y = 0.3 + 0.5 * x - 0.2 * x ** 2 + 0.05 * x ** 3 + 0.01 * x ** 4
    yy = np.stack([y, y * 2])
    yy[1, 10] = np.nan  # una serie con hueco
    aj, res = c4.ajuste_polinomial(anios, yy)
    err = np.nanmax(np.abs(res))
    chequear("recupera un polinomio de grado 4 (con y sin huecos)", err < 1e-8, f"max|res|={err:.1e}")
    d = c4.delta_referencia(anios, aj, (1985, 2014))
    m = (anios >= 1985) & (anios <= 2014)
    chequear("Delta T tiene media 0 en la referencia", abs(np.nanmean(d[0, m])) < 1e-10)


def prueba_particion():
    print("3. Particion V + M + S")
    anios = np.arange(1950, 2100)
    n = anios.size
    nm, ns = 15, 3
    sigma, phi = 0.4, 0.3
    tau = np.clip((anios - 1950) / 150.0, 0, None)
    b = RNG.normal(1.0, 0.25, nm)            # sensibilidad de cada modelo
    k = np.array([2.0, 3.0, 4.0])           # intensidad de cada escenario
    senal = (b[:, None, None] * k[None, :, None]) * tau[None, None, :] ** 2
    # el historico (<=2014) es comun a los tres escenarios
    hist = anios <= 2014
    senal[:, :, hist] = (b[:, None] * 3.0)[:, :, None] * tau[hist] ** 2
    ruido = ar1(n, phi, sigma, (nm, ns))
    ruido[:, 1:, hist] = ruido[:, :1, hist]  # misma corrida historica
    x = senal + ruido
    aj, res = c4.ajuste_polinomial(anios, x)
    ref = (1985, 2014)
    delta = c4.delta_referencia(anios, aj, ref)
    v = c4.varianza_interna(anios, res)
    p = c4.particion(delta, v)
    delta_true = c4.delta_referencia(anios, senal, ref)
    pt = c4.particion(delta_true, np.full(n, sigma ** 2))
    i50, i90 = np.searchsorted(anios, 2050), np.searchsorted(anios, 2090)
    # V: el residuo de un ajuste de 5 parametros sobre 150 anios conserva
    # casi toda la varianza del AR(1); se pide +-15 %.
    rv = np.nanmean(v[i50:i90]) / sigma ** 2
    chequear("V(t) recupera la varianza del ruido (+-15 %)", abs(rv - 1) < 0.15, f"V/sigma2={rv:.3f}")
    rm = p["M"][i90] / pt["M"][i90]
    chequear("M(2090) recupera la varianza entre modelos (+-20 %)", abs(rm - 1) < 0.20, f"M/M_true={rm:.3f}")
    rs = p["S"][i90] / pt["S"][i90]
    chequear("S(2090) recupera la varianza entre escenarios (+-20 %)", abs(rs - 1) < 0.20, f"S/S_true={rs:.3f}")
    ok_frac = np.allclose((p["fV"] + p["fM"] + p["fS"])[np.isfinite(p["fV"])], 1.0)
    chequear("fV + fM + fS = 1", ok_frac)
    # S debe crecer hacia el final y ser ~0 en el historico
    chequear("S ~ 0 antes de 2015 y crece despues",
             p["S"][np.searchsorted(anios, 2010)] < 0.05 * p["S"][i90] and p["S"][i90] > p["S"][i50])


def prueba_toe():
    print("4. TOE")
    anios = np.arange(2000, 2100)
    g = 0.02 * (anios - 2000) + 0.001  # 0.02 degC/anio (+0.001: sin empates exactos con kappa)
    v = np.full(anios.size, 0.25)  # sigma = 0.5
    # g/0.5 > 1 -> anios-2000 >= 25 -> 2025 ; kappa=2 -> 2050
    t1 = c4.toe(anios, g, v, 1)
    t2 = c4.toe(anios, g, v, 2)
    chequear("kappa=1 -> 2025, kappa=2 -> 2050", t1 == (2025.0, 2025.0) and t2 == (2050.0, 2050.0),
             f"{t1}, {t2}")
    gneg = -g
    chequear("senal negativa se orienta por su signo", c4.toe(anios, gneg, v, 1) == (2025.0, 2025.0))
    c = np.ones(anios.size)
    c[60] = 0  # vuelve a bajar en 2060
    chequear("sostenido = despues de la ultima caida",
             c4.anio_sostenido(anios, c) == 2061.0 and c4.anio_primero(anios, c) == 2000.0)
    chequear("si no cumple al final -> NaN", np.isnan(c4.anio_sostenido(anios, np.r_[np.ones(99), 0])))


def prueba_tod():
    print("5. ToD")
    anios = np.arange(1850, 2100)
    fin = 2099
    trop = 1.5 * np.clip((anios - 1950) / 150.0, 0, None) ** 2 + ar1(anios.size, 0.3, 0.1)
    w = c4.indice_calentamiento(anios, trop, fin)
    chequear("W(t) solo desde TOD_INICIO (NaN antes) y suave",
             np.all(np.isnan(w[anios < c4.TOD_INICIO])) and np.all(np.isfinite(w[(anios >= c4.TOD_INICIO) & (anios <= fin)])))
    y = 1.0 * np.nan_to_num(w) + ar1(anios.size, 0.5, 0.3)
    td, ts, pv, _ = c4.tod(anios, y, w, fin)
    chequear("detecta una senal real", np.isfinite(td), f"ToD={td}")
    # Tasa de falsas detecciones con ruido AR(1) puro, direccion fijada a
    # priori (+1), para las dos formulas de n_eff. Criterio: a lo sumo el
    # doble del nominal (10 %). La autocorrelacion estimada con ~100 anios
    # sale sesgada hacia abajo, por lo que ninguna correccion con r
    # estimada llega exactamente al 5 %; se reporta la tasa obtenida.
    nrep, fin_obs = 400, 2025
    for phi in (0.2, 0.5):
        falsas = {"bretherton": 0, "gopika": 0, "dos_colas": 0}
        for _ in range(nrep):
            yy = ar1(anios.size, phi, 0.3)
            falsas["bretherton"] += np.isfinite(c4.tod(anios, yy, w, fin_obs, 1, formula="bretherton")[0])
            falsas["gopika"] += np.isfinite(c4.tod(anios, yy, w, fin_obs, 1, formula="gopika")[0])
            falsas["dos_colas"] += np.isfinite(c4.tod(anios, yy, w, fin_obs, 0, formula="bretherton")[0])
        tasa = {k: v / nrep for k, v in falsas.items()}
        print(f"     AR(1) phi={phi}: falsas detecciones (nominal 5 %): n_eff adoptado "
              f"{tasa['bretherton']:.3f}, r^2 literal de Gopika {tasa['gopika']:.3f}, "
              f"dos colas {tasa['dos_colas']:.3f}")
        chequear(f"phi={phi}: falsas detecciones con n_eff adoptado <= 10 %", tasa["bretherton"] <= 0.10)
        chequear(f"phi={phi}: falsas detecciones a dos colas <= 10 %", tasa["dos_colas"] <= 0.10)
    ne = c4.n_efectivo(ar1(2000, 0.5, 1.0))
    # teorico para AR(1): n (1-phi^2)/(1+phi^2) = 0.6 n ; con corte de rezagos ~0.6
    chequear("n_eff de AR(1) phi=0.5 ~ 0.6 n", 0.5 < ne / 2000 < 0.7, f"n_eff/n={ne / 2000:.2f}")


def prueba_campo():
    print("6. Version por punto de grilla (mapas)")
    anios = np.arange(1851, 2101)
    n = 12
    # V acumulada = varianza_interna
    res = RNG.normal(0, 0.5, (n, 3, anios.size))
    res[0, :, :5] = np.nan
    s1 = np.nansum(res, axis=1)
    s2 = np.nansum(res ** 2, axis=1)
    cnt = np.isfinite(res).sum(axis=1)
    va = c4.varianza_interna_acumulada(s1, s2, cnt)
    ve = np.stack([c4.varianza_interna(anios, res[i]) for i in range(n)])
    chequear("V acumulada = varianza_interna", np.allclose(va, ve, equal_nan=True, rtol=1e-9),
             f"max dif={np.nanmax(np.abs(va - ve)):.1e}")
    # TOE primero vectorizado = toe()
    g = np.cumsum(RNG.normal(0.02, 0.05, (n, anios.size)), axis=1) * RNG.choice([-1, 1], (n, 1))
    vv = np.full((n, anios.size), 0.09)
    t_c = c4.toe_primero_campo(anios, g, vv, 1)
    t_e = np.array([c4.toe(anios, g[i], vv[i], 1)[0] for i in range(n)])
    chequear("TOE primero vectorizado = toe()", np.array_equal(t_c, t_e, equal_nan=True))
    # ToD vectorizado = tod()
    trop = 1.5 * np.clip((anios - 1950) / 150.0, 0, None) ** 2 + ar1(anios.size, 0.3, 0.1)
    w = c4.indice_calentamiento(anios, trop, 2100)
    escala = RNG.uniform(0, 1.2, (n, 1))
    y = escala * np.nan_to_num(w) + ar1(anios.size, 0.4, 0.3, (n,))
    y[3] = np.nan            # punto de tierra
    y[:, -1] = np.nan        # anio sin dato en todas las series (como 2100 en algun modelo)
    for d in (1, 0):
        tc = c4.tod_campo(anios, y, w, 2100, direccion=d)
        te = np.array([np.nan if np.isnan(y[i]).all() else
                       c4.tod(anios, np.where(np.arange(anios.size) == anios.size - 1, np.nan, y[i]),
                              w, 2100, direccion=d)[0] for i in range(n)])
        chequear(f"ToD vectorizado = tod() (direccion={d})", np.array_equal(tc, te, equal_nan=True),
                 f"{tc} vs {te}" if not np.array_equal(tc, te, equal_nan=True) else "")


def main():
    print("== r00: prueba de metodos con series sinteticas ==")
    prueba_trimestres()
    prueba_ajuste()
    prueba_particion()
    prueba_toe()
    prueba_tod()
    prueba_campo()
    if FALLAS:
        print(f"\n{len(FALLAS)} prueba(s) fallaron: {', '.join(FALLAS)}")
        sys.exit(1)
    print("\nTodas las pruebas pasaron.")


if __name__ == "__main__":
    main()
