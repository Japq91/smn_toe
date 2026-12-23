#!/usr/bin/env python3
"""plot05 -- Figura 5 del informe E4: figures/e4/e4_05_mapas_toe.png

Mapa del anio de emergencia (TOE de Szabo y Szepszo) de la TSM anual,
punto por punto de grilla, como Gopika et al. 2024 y con la escala de
uncert_cmip: conjunto de 15 modelos y 3 escenarios, kappa = 1, referencia
1951-1980. Filas = ruido de los modelos y ruido observado; columna derecha
= recuadro de la costa del Peru (como los mapas de uncert_cmip).

Entrada: mapas_toe_tod.nc (r08)
Uso: python3 scripts_e4/plot05_mapas_toe.py   (o bash rune4plot.sh 05)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)



def main():
    filas = [(r, REF, 1, "anual") for r in RUIDOS]
    fig = figura_toe("toe_m1", filas, f"TOE de la TSM anual por punto de grilla (conjunto de {len(SEL)} modelos)",
                     robusta=True)
    guardar(fig, "05_mapas_toe")


if __name__ == "__main__":
    main()
