#!/usr/bin/env python3
"""plotA04 -- Figura A4 del informe E4: figures/e4/e4_A04_mapas_toe_kappa2.png

Como la Figura 5 con kappa = 2 (Hawkins y Sutton 2012), con los dos
ruidos.

Entrada: mapas_toe_tod.nc (r08)
Uso: python3 scripts_e4/plotA04_mapas_toe_kappa2.py   (o bash rune4plot.sh A04)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)



def main():
    filas = [(r, REF, 2, "anual") for r in RUIDOS]
    fig = figura_toe("toe_m1", filas, f"TOE de la TSM anual por punto de grilla con κ = 2 ({NOM_REF[REF]})",
                     robusta=True)
    guardar(fig, "A04_mapas_toe_kappa2")


if __name__ == "__main__":
    main()
