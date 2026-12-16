#!/usr/bin/env python3
"""plotA12 -- Figura A12 del informe E4: figures/e4/e4_A12_pluma_decadal.png

La Figura 2 (pluma de incertidumbre al estilo de la Fig. 2 de Hawkins y
Sutton 2011) con la variabilidad interna de MEDIAS DE 10 ANIOS, como en
el original, en vez de la interanual. Es solo para comparar con esa
figura: el TOE y la Figura 3 del informe usan la V anual, como Szabo y
Szepszo (2016, p. 243: "yearly annual and seasonal means were applied
instead of the decadal averages used by HS"; files_pdf/szabo2016quantifying.pdf).

Que cambia respecto de la Figura 2:
  - V_dec(t): los residuos del polinomio (r02) se promedian primero en
    ventanas centradas de 10 anios, y despues se calcula V igual que en
    r03 (c4.varianza_interna: varianza de todos los modelos y escenarios
    en [t-30, t-1], media movil de 10 anios hacia atras). Con promedios
    de 10 anios la varianza baja mucho, porque la variabilidad interanual
    se cancela en el promedio.
  - Ruido observado (linea punteada): V_dec(t) por la razon entre la
    varianza de las medias de 10 anios del residuo de ERSSTv5 y la de los
    modelos (1951-2025), igual que V_corr en r03 pero con medias de 10
    anios.
  - ERSSTv5 en negro como media de 10 anios centrada (y en gris fino la
    serie anual).
  - G, M y S no cambian: vienen de los ajustes polinomiales, que ya son
    suaves, y promediarlos en 10 anios casi no los altera.

Entrada: particion.csv (r03), senal_residuo_1951-2098.nc (r02),
         series_estacionales_*.nc (r01)
Uso: python3 scripts_e4/plotA12_pluma_decadal.py   (o bash rune4plot.sh A12)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot02_pluma_incertidumbre import figura  # noqa: E402


def main():
    figura(decadal=True, nombre="A12_pluma_decadal")


if __name__ == "__main__":
    main()
