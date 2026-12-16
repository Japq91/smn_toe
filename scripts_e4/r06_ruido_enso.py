#!/usr/bin/env python3
"""Paso r06 del calculo de E4: cuanto de la dispersion entre modelos en
el cambio de la variabilidad interanual y de los eventos (resultados de
E3) puede explicarse solo por la variabilidad interna (recomendacion de
E3, Seccion Limitaciones: "un miembro por modelo").

Con un solo miembro por modelo no se pueden separar las dos fuentes
corrida por corrida, pero si estimar cuanto varia una metrica de 30
anios por puro azar dentro de un mismo modelo: se mide en ventanas de
30 anios del historico (1850-2014), donde el forzamiento cambia poco
frente al de los escenarios.

  sigma3m_pct  cambio de la desviacion estandar de Anom3m (%, q05 de E3).
               Varianza interna del cambio entre dos ventanas
               independientes: 2 * var(sigma_w) / media(sigma_w)^2 * 1e4,
               con sigma_w de las ventanas moviles de 30 anios del
               historico (variabilidad_movil_30a.csv de E3).
  n_eventos,   cambio del numero de eventos (y de eventos fuertes o
  n_fuerte_mas mayores) en 30 anios (q08 de E3). Varianza interna del
               cambio: 2 * var(N_w), con N_w el conteo en ventanas
               moviles de 30 anios del historico (eventos de q07).

  fraccion_interna = media entre modelos de la varianza interna /
                     varianza entre modelos del cambio proyectado.
  ~1 o mas: la dispersion entre modelos es compatible con puro azar; las
  diferencias entre modelos no indican respuestas fisicas distintas.
  << 1: los modelos difieren en su respuesta mas alla del azar.

Las ventanas moviles se solapan: la varianza entre ventanas es un
estimador aproximado (sin sesgo grande, pero con incertidumbre mayor
que la de ventanas independientes).

Salida: data/processed/e4/ruido_enso.csv
  metrica, serie (caja o indice), escenario, periodo, n_modelos,
  mediana_cambio, var_entre_modelos, var_interna, fraccion_interna,
  sd_entre_modelos, sd_interna

Uso: python3 scripts_e4/r06_ruido_enso.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_e4 as c4  # noqa: E402

c3 = c4.c3
VENTANA = 30
HIST_FIN = 2014
INDICES = ["ONI", "RONI", "ICEN"]
FUERTE_MAS = {"fuerte", "muy_fuerte", "extraordinario"}  # igual que q08 de E3


def fila(metrica, serie, esc, per, cambio, var_int):
    cambio = np.asarray(cambio, dtype=float)
    var_entre = float(np.nanvar(cambio, ddof=1))
    vi = float(np.nanmean(var_int))
    return dict(metrica=metrica, serie=serie, escenario=esc, periodo=per,
                n_modelos=int(np.isfinite(cambio).sum()), mediana_cambio=float(np.nanmedian(cambio)),
                var_entre_modelos=var_entre, var_interna=vi, fraccion_interna=vi / var_entre,
                sd_entre_modelos=np.sqrt(var_entre), sd_interna=np.sqrt(vi))


def main():
    grupo = c4.modelos_grupo()
    e3 = c3.E3_DIR
    filas = []

    # --- variabilidad (sigma de Anom3m) ---
    mov = pd.read_csv(c4.requiere(e3 / "variabilidad_movil_30a.csv", "rune3.sh q05"))
    vc = pd.read_csv(c4.requiere(e3 / f"variabilidad_cajas_ref{c3.REF[0]}-{c3.REF[1]}.csv", "rune3.sh q05"))
    # ventanas completamente dentro del historico; el historico es igual en
    # los tres escenarios: se toma una vez (ssp245)
    h = mov[(mov.escenario == "ssp245") & mov.number.isin(grupo)
            & (mov.anio_central - VENTANA // 2 >= c4.SERIE[0])
            & (mov.anio_central + VENTANA // 2 - 1 <= HIST_FIN)]
    for caja in ("nino34", "nino12"):
        hc = h[h.caja == caja].groupby("number").sigma_3m
        var_int = (2 * hc.var(ddof=1) / hc.mean() ** 2 * 1e4).reindex(grupo)
        for esc in c4.ESCENARIOS:
            for per in c3.PERIODOS_FUTUROS:
                q = vc[(vc.caja == caja) & (vc.escenario == esc) & (vc.periodo == per)].set_index("number")
                filas.append(fila("sigma3m_pct", caja, esc, per,
                                  q.reindex(grupo).delta_sigma_3m_pct.values, var_int.values))

    # --- eventos ---
    ce = pd.read_csv(c4.requiere(e3 / f"cambio_eventos_ref{c3.REF[0]}-{c3.REF[1]}.csv", "rune3.sh q08"))
    ev = pd.read_csv(c4.requiere(e3 / "eventos_ssp245_1850-2100.csv", "rune3.sh q07"),
                     parse_dates=["inicio"])
    ev = ev[ev.number.isin(grupo) & (ev.inicio.dt.year <= HIST_FIN)]
    inicios = np.arange(c4.SERIE[0], HIST_FIN - VENTANA + 2)
    for ind in INDICES:
        e = ev[ev.indice == ind]
        var_int = {}
        for metrica, mascara in (("n_eventos", None), ("n_fuerte_mas", FUERTE_MAS)):
            vi = {}
            for n in grupo:
                en = e[e.number == n]
                if mascara is not None:
                    en = en[en.categoria_oficial.isin(mascara)]
                anios_ev = en.inicio.dt.year.values
                # IITM-ESM empieza en 1900: solo ventanas con datos
                primero = 1900 if n == "M26" else c4.SERIE[0]
                cuentas = [((anios_ev >= a) & (anios_ev < a + VENTANA)).sum()
                           for a in inicios if a >= primero]
                vi[n] = 2 * np.var(cuentas, ddof=1)
            var_int[metrica] = pd.Series(vi).reindex(grupo).values
        for esc in c4.ESCENARIOS:
            q = ce[(ce.indice == ind) & (ce.escenario == esc) & ce.number.isin(grupo)]
            ref = q[q.periodo == "ref"].set_index("number")
            for per in c3.PERIODOS_FUTUROS:
                fut = q[q.periodo == per].set_index("number")
                for metrica in ("n_eventos", "n_fuerte_mas"):
                    cambio = (fut[metrica] - ref[metrica]).reindex(grupo).values
                    filas.append(fila(metrica, ind, esc, per, cambio, var_int[metrica]))

    tabla = pd.DataFrame(filas)
    tabla.to_csv(c4.E4_DIR / "ruido_enso.csv", index=False, float_format="%.4g")
    print("Listo: ruido_enso.csv", file=sys.stderr)
    r = tabla[tabla.periodo == "P2"].pivot_table(index=["metrica", "serie"], columns="escenario",
                                                  values="fraccion_interna")
    print("  fraccion de la varianza entre modelos explicable por variabilidad interna (P2):",
          file=sys.stderr)
    print(r.round(2).to_string(), file=sys.stderr)


if __name__ == "__main__":
    main()
