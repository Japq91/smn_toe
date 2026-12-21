#!/usr/bin/env python3
"""plotA16 -- Figura A16 del informe E4: figures/e4/e4_A16_area_detectada.png

Porcentaje del area oceanica del dominio (30S-30N, ponderada por cos(lat),
solo puntos con mar en los 15 modelos) donde la senal de la TSM anual ya
se detecto (ToD, discontinuas) o ya emergio (anio de emergencia de cada
modelo, continuas), en funcion del anio, como la Fig. 3c-d de Gopika et
al. (2024): todos los puntos y los 45 pares juntos. Emergencia con kappa
= 1 y 2, ruido de los modelos, referencia 1985-2014. En negro, el ToD de
ERSSTv5 (hasta 2025; regresion desde 1921 y desde 1960).

Entrada: mapas_toe_tod.nc (r08)
Uso: python3 scripts_e4/plotA16_area_detectada.py   (o bash rune4plot.sh A16)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)



def porcentaje(da, peso, anios):
    """% del area (y de los pares, si da tiene number/escenario) con anio <= a."""
    v = da.values
    w = np.broadcast_to(peso.values, v.shape)
    mar = np.isfinite(peso.values)
    w = np.where(np.broadcast_to(mar, v.shape), w, 0.0)
    tot = w.sum()
    return np.array([100 * np.where(np.isfinite(v) & (v <= a), w, 0).sum() / tot for a in anios])


def main():
    m = mapas()
    peso = np.cos(np.deg2rad(m.lat)).broadcast_like(m.razon_ruido_obs.sel(estacion="anual"))
    peso = peso.where(oceano())
    anios = np.arange(1950, FIN + 1)
    fig, ax = plt.subplots(figsize=(10, 5), layout="constrained")
    ax.plot(anios, porcentaje(m.tod_modelo.sel(variable="sst", estacion="anual"), peso, anios), color="#D55E00",
            ls="--", lw=1.8, label="detectada (ToD, 95 %), modelos")
    for k, col in zip(KAPPAS, ("#0072B2", "#56B4E9")):
        e = m.toe_m1_modelo.sel(referencia=REF, ruido="modelos", kappa=k, estacion="anual")
        ax.plot(anios, porcentaje(e, peso, anios), color=col, lw=1.8, label=f"emergida (κ = {k}), modelos")
    ao = anios[anios <= c4.OBS_FIN]
    for ini, ls in ((c4.TOD_INICIO, "--"), (c4.TOD_INICIO_OBS_ALT, ":")):
        ax.plot(ao, porcentaje(m.tod_obs.sel(inicio=ini, variable="sst", estacion="anual"), peso, ao), color="k",
                ls=ls, lw=1.6, label=f"detectada, ERSSTv5 (regresión desde {ini})")
    ax.axvline(c4.OBS_FIN, color="0.6", lw=0.7, ls=":")
    ax.set_xlim(anios[0], FIN)
    ax.set_ylim(0, 100)
    ax.set_xlabel("Año")
    ax.set_ylabel("% del área oceánica 30°S-30°N")
    ax.grid(lw=0.4, alpha=0.4)
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    fig.suptitle("Área donde el calentamiento de la TSM anual ya se detectó o ya emergió")
    guardar(fig, "A16_area_detectada")


if __name__ == "__main__":
    main()
