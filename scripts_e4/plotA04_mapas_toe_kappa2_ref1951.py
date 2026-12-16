#!/usr/bin/env python3
"""plotA04 -- Figura A4 del informe E4: figures/e4/e4_A04_mapas_toe_kappa2_ref1951.png

Como la Figura 5 con kappa = 2 (Hawkins y Sutton 2012; referencia
1985-2014) y con la referencia 1951-1980 (kappa = 1), con los dos ruidos.

Entrada: mapas_toe_tod.nc (r08)
Uso: python3 scripts_e4/plotA04_mapas_toe_kappa2_ref1951.py   (o bash rune4plot.sh A04)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)



def main():
    filas = [(r, REF, 2, "anual") for r in RUIDOS] + [(r, REF_ALT, 1, "anual") for r in RUIDOS]
    fig = figura_toe("toe_m1", filas, f"TOE de la TSM anual por punto de grilla: κ = 2 y {NOM_REF[REF_ALT]}")
    guardar(fig, "A04_mapas_toe_kappa2_ref1951")


if __name__ == "__main__":
    main()
