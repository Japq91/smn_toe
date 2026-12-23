#!/usr/bin/env python3
"""plotA12 -- Figura A12 del informe E4: figures/e4/e4_A12_mapas_como_gopika.png

Mapas del tiempo de deteccion, del anio de emergencia y de sus
"controles" (ruido y senal) de la TSM anual, con la misma disposicion
que la Fig. 4 de Gopika et al. (2024), en toda la franja 30S-30N:
  (a) ToD, mediana de los 45 pares modelo-escenario (95 %);
  (b) anio de emergencia de cada modelo, mediana (kappa = 1, ruido de los
      modelos, ref. 1951-1980);
  (c) ruido sqrt(V) del conjunto en 2025;
  (d) senal G del conjunto en 2098 (15 modelos, 3 escenarios);
  (e) ToD de ERSSTv5 (regresion desde 1951, datos hasta 2025);
  (f) como (b) pero con el ruido observado. Gopika muestran aqui el ToE
      de las observaciones; con el metodo de Szabo y Szepszo la senal sale
      de los modelos, y lo observado entra por el ruido.
Achurado negro (///) en (a), (b) y (f): el 80 % o mas de los pares ya detecta /
ya emergio en 2025 (Gopika: 2022).

Entrada: mapas_toe_tod.nc (r08), mapas_senal_ruido.nc (r08b)
Uso: python3 scripts_e4/plotA12_mapas_como_gopika.py   (o bash rune4plot.sh A12)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)
from plot07_mapas_tod import achurar  # noqa: E402

NIV_RUIDO = np.arange(0, 1.01, 0.1)
NIV_SENAL = np.arange(0, 5.01, 0.5)


def barra(fig, im, ax, niv, label, cada=1, extend="both"):
    cb = fig.colorbar(im, ax=ax, orientation="horizontal", ticks=niv[::cada], extend=extend,
                      shrink=0.85, aspect=40, pad=0.04, label=label)
    cb.ax.tick_params(labelsize=7)
    if len(niv[::cada]) > 12:
        cb.ax.tick_params(axis="x", labelrotation=90)


def main():
    m = mapas()
    sr = nc("mapas_senal_ruido.nc")
    te = m.toe_m1_modelo.sel(referencia=REF, kappa=1, estacion="anual")
    td = m.tod_modelo.sel(variable="sst", estacion="anual")
    anios = {"tod": m.tod_modelo_mediana.sel(variable="sst", estacion="anual"),
             "toe": m.toe_m1_modelo_mediana.sel(referencia=REF, ruido="modelos", kappa=1, estacion="anual"),
             "tod_obs": m.tod_obs.sel(variable="sst", estacion="anual"),
             "toe_obs": m.toe_m1_modelo_mediana.sel(referencia=REF, ruido="obs", kappa=1, estacion="anual")}
    anios = {k: v.where(oceano()) for k, v in anios.items()}
    niv = niveles_robustos(list(anios.values()))      # escala comun a los cuatro mapas de anios
    fig, axs = plt.subplots(3, 2, figsize=(12, 7.2), layout="constrained", sharex=True, sharey=True)
    # (a) ToD modelos, (b) TOE modelos
    a = axs[0, 0]
    im = mapa_anio(a, anios["tod"], niv, "ToD (95 %), mediana de 45 pares", letra=LETRAS[0])
    marcar_no(a, anios["tod"])
    achurar(a, td)
    barra(fig, im, a, niv, "Año")
    a = axs[0, 1]
    im = mapa_anio(a, anios["toe"], niv, "Año de emergencia (κ = 1), variabilidad de los modelos, mediana", letra=LETRAS[1])
    marcar_no(a, anios["toe"])
    achurar(a, te.sel(ruido="modelos"))
    barra(fig, im, a, niv, "Año")
    # (c) ruido, (d) senal
    a = axs[1, 0]
    cm, norm = p0.discreta("turbo", NIV_RUIDO)
    im = p0.mapa(a, sr.ruido.sel(anio_ruido=c4.OBS_FIN).where(oceano()).sel(lon=slice(*LON)), cm, norm,
                 f"Variabilidad natural √V del conjunto en {c4.OBS_FIN}", letra=LETRAS[2])
    ejes_geo(a)
    barra(fig, im, a, NIV_RUIDO, "°C", extend="max")
    a = axs[1, 1]
    cm, norm = p0.discreta("YlOrRd", NIV_SENAL)
    im = p0.mapa(a, sr.senal.sel(anio_senal=FIN).where(oceano()).sel(lon=slice(*LON)), cm, norm,
                 f"Señal G del conjunto en {FIN} (3 escenarios, {NOM_REF[REF]})", letra=LETRAS[3])
    ejes_geo(a)
    barra(fig, im, a, NIV_SENAL, "°C")
    # (e) ToD ERSSTv5, (f) TOE con ruido observado
    a = axs[2, 0]
    im = mapa_anio(a, anios["tod_obs"], niv, f"ToD (95 %), ERSSTv5, regresión desde {c4.TOD_INICIO}", letra=LETRAS[4])
    marcar_no(a, anios["tod_obs"])
    barra(fig, im, a, niv, "Año")
    a = axs[2, 1]
    im = mapa_anio(a, anios["toe_obs"], niv, "Año de emergencia (κ = 1), variabilidad observada, mediana", letra=LETRAS[5])
    marcar_no(a, anios["toe_obs"])
    achurar(a, te.sel(ruido="obs"))
    barra(fig, im, a, niv, "Año")
    nota_escala(fig, f"Blanco: sin detección hasta {c4.OBS_FIN}. Achurado: ≥ 80 % de los pares ya en {c4.OBS_FIN}. "
                     "Gris: tierra o sin datos.")
    fig.suptitle("Detección, emergencia y sus controles en la TSM anual (como Gopika et al. 2024, Fig. 4)")
    guardar(fig, "A12_mapas_como_gopika")


if __name__ == "__main__":
    main()
