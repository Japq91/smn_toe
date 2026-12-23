#!/usr/bin/env python3
"""plotA03 -- Figura A3 del informe E4: figures/e4/e4_A03_mapas_toe_trimestres.png

Como la Figura 5 (TOE del conjunto por punto de grilla, kappa = 1,
referencia 1951-1980) para cada trimestre. Filas = trimestres, columnas =
ruido de los modelos y ruido observado (solo el Pacifico).

Entrada: mapas_toe_tod.nc (r08)
Uso: python3 scripts_e4/plotA03_mapas_toe_trimestres.py   (o bash rune4plot.sh A03)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot00_comun_e4 import *  # noqa: F401,F403  (config, cargas y funciones de dibujo comunes)



def main():
    m = mapas()
    datos = {(est, ruido): m.toe_m1.sel(referencia=REF, ruido=ruido, kappa=1, estacion=est).where(oceano())
             for est in TRIM for ruido in RUIDOS}
    niv = niveles_robustos(list(datos.values()))      # escala comun a los 8 mapas
    fig, axs = plt.subplots(len(TRIM), 2, figsize=(12, 1.3 * len(TRIM) + 0.9), layout="constrained",
                            sharex=True, sharey=True)
    for i, est in enumerate(TRIM):
        for j, ruido in enumerate(RUIDOS):
            da = datos[(est, ruido)]
            im = mapa_anio(axs[i, j], da, niv, f"{est}, {NOM_RUIDO[ruido]}", letra=LETRAS[2 * i + j])
            marcar_no(axs[i, j], da)
    barra_anio(fig, im, axs, niv, label="Año de emergencia", shrink=0.9, aspect=35)
    hay_no = any(bool((d.isnull() & oceano()).any()) for d in datos.values())
    nota_escala(fig, (f"Blanco: no emerge antes de {FIN}. " if hay_no else "") + "Gris: tierra o sin datos.")
    fig.suptitle(f"TOE de la TSM por trimestre (conjunto, κ = 1, {NOM_REF[REF]})")
    guardar(fig, "A03_mapas_toe_trimestres")


if __name__ == "__main__":
    main()
