# data/processed/e4/

Salidas del Entregable 4 (partición de incertidumbre, TOE y ToD),
generadas por `scripts_e4/rXX_*.py` (`./rune4.sh`). Solo se versiona
este README; el resto se regenera en cada máquina. Las decisiones de
método están en `scripts_e4/README.md`.

Convenciones:

- `number` = M01..M40 (`data/processed/e2/model_registry_e2.csv`). Desde
  r03, solo los 15 modelos seleccionados en E2.
- `escenario` ∈ {ssp245, ssp370, ssp585}; en las tablas de TOE también
  `todos` (la media de los tres, como Szabó).
- `variable` ∈ {nino34, nino12, rel34, rel12}; `rel` es la caja menos la
  TSM 30°S–30°N. r01 trae además `trop30`.
- `estacion` ∈ {anual, DJF, MAM, JJA, SON}; DJF tiene el año de enero.
- `referencia` ∈ {1985-2014 (principal), 1951-1980}.
- `ruido` ∈ {modelos, obs}. `obs` es V(t) reescalado al nivel de ERSSTv5.
- `kappa` ∈ {1, 2}.
- Años de TOE/ToD: NaN = no emerge o no se detecta antes de 2098 (2025
  en ERSSTv5).

## `series_estacionales_1850-2100.nc` (r01)

- `tos(number, escenario, variable, estacion, anio)` [°C]: los 40 modelos.
- `tos_obs(variable, estacion, anio_obs)` [°C]: ERSSTv5, 1854–2026 (2026
  incompleto).

## `senal_residuo_1951-2098.nc` (r02)

- `ajuste` y `residuo` (number, escenario, variable, estacion, anio):
  polinomio de 4.º orden en 1951–2098 (período común) y serie menos polinomio.
- `delta(referencia, …)`: ajuste menos su media en la referencia.
- `residuo_corto`: residuo de los modelos con el polinomio ajustado en
  1951–2025.
- `ajuste_obs` y `residuo_obs`: lo mismo para ERSSTv5.

## `particion.csv` (r03)

Una fila por (referencia, variable, estacion, anio), 1951–2098. V es NaN
hasta 1989 (30 años de ventana + 10 de media móvil, como uncert_cmip).

- `G`: media de ΔT.
- `V`, `M`, `S`, `T` [°C²].
- `fV`, `fM`, `fS`: fracciones de T.
- `STN` = G/√T.
- `GV` = |G|/√V.
- `V_corr`, `GV_corr`: con el ruido reescalado a ERSSTv5.

## `senal_escenarios.csv` (r03)

ΔT de los 15 modelos por escenario y año: `G_esc` (media), `mediana`,
`p10`, `p90`, `minimo`, `maximo`, `n_modelos`. Sirve para la pluma.

## `ruido_obs.csv` (r03)

`V_obs`, `V_mod` y `razon` = V_obs/V_mod (residuos 1951–2025). Se da por
variable y estación, para el conjunto (`number` = conjunto) y por modelo.

## `ruido_modelos.nc` (r03)

- `V_modelo(variable, estacion, number, anio)`: V(t) de cada modelo, con
  sus tres escenarios.
- `V_conjunto`.

## `toe_conjunto.csv` y `toe_por_modelo.csv` (r04)

`toe_primero` (primer cruce, definición de Szabó: es el que se reporta) y
`toe_sostenido` (desde el cual ya no baja de κ; control).

## `tod.csv` y `tod_pvalores.nc` (r05)

- `tod.csv`, una fila por serie (`fuente` = modelo u obs):
  - `tod`: hasta 2098 en los modelos y hasta 2025 en ERSSTv5.
  - `tod_2025`: el modelo cortado en 2025, para comparar con lo
    observado.
  - `pendiente_fin`, `p_fin`.
  - Solo en ERSSTv5: `tod_ini1960`, `pendiente_fin_ini1960` y
    `p_fin_ini1960` (regresión desde 1960).
- `tod_pvalores.nc`: p y pendiente de la regresión para cada fin de ventana T (modelos y ERSSTv5).
- `tod_obs_inicio.csv` (variable, estacion, inicio, tod, p_fin): ToD de ERSSTv5 con la regresión desde 1890, 1895, ..., 1980 (Gopika et al., Fig. 9).
- `tod_obs_variantes.csv` (variable, fin, formula, inicio, tod, p_fin): ToD de ERSSTv5 (TSM anual de nino34, nino12 y la caja EEP de Gopika et al., ~2°S–2°N, 180°–100°O) con fin 2025 y 2022 y con las dos fórmulas de n_eff (`bretherton`, la adoptada; `gopika`, r_e²), para cada año de inicio. Compara con Gopika et al., Fig. 9a. `python3 scripts_e4/r05_tod.py variantes` lo regenera solo.

## `ruido_enso.csv` (r06)

Por métrica (`sigma3m_pct`, `n_eventos`, `n_fuerte_mas`), serie (caja o
índice), escenario y periodo (P1, P2):

- `var_entre_modelos`: varianza entre los 15 modelos del cambio de E3.
- `var_interna`: varianza del mismo cambio por puro azar, medida en
  ventanas de 30 años del histórico de cada modelo.
- `fraccion_interna` = var_interna / var_entre_modelos. Si es ~1 o más,
  la dispersión es compatible con azar; si es mucho menor que 1, los
  modelos difieren en su respuesta.

## Resúmenes (r07)

- `resumen_particion.csv`: valores en 2030, 2050, 2070 y 2090, y años en
  que M supera a V y en que S supera a M.
- `resumen_toe_conjunto.csv`: TOE (primer cruce) del conjunto, en formato
  ancho.
- `resumen_toe_rango.csv`: TOE del conjunto como rango, que es como se
  presenta: `toe_ruido_modelos` (Szabó literal), `toe_ruido_obs` (V
  reescalado a ERSSTv5), `rango_txt` ("2023-2031"), `par_txt`
  ("modelos / obs") y `obs_retrasa_anios`.
- `resumen_toe_modelos.csv` y `resumen_tod.csv`: mediana, p10 y p90
  entre modelos. "No emerge" cuenta como posterior a 2098; las columnas
  `*_txt` dicen ">2098". Incluyen `n_emerge` y `n_ya_2025`.
- `contraste_metodos.csv`: TOE M1 (κ = 1, referencia principal, ruido de
  los modelos) frente a ToD, por modelo y escenario.
- `hipotesis_nino12_nino34.csv`: diferencia pareada TOE(Niño 1+2) −
  TOE(Niño 3.4) por modelo y escenario, con conteo y Wilcoxon. Hipótesis
  de E1: Niño 1+2 emerge más tarde.

## `mapas_toe_tod.nc` (r08)

Por punto de grilla (30°S–30°N, ~2°):

- `toe_m1(referencia, ruido, kappa, estacion, lat, lon)`: año de
  emergencia del conjunto (M1).
- `toe_m1_modelo`: lo mismo, por modelo y escenario.
- `toe_m1_modelo_mediana`: mediana entre modelos y escenarios.
- `fV`, `fM`, `fS`, `G`: en 2050 y 2090.
- `razon_ruido_obs`: V_ERSSTv5 / V_modelos.
- `n_modelos`: modelos con mar en el punto. Todas las demás variables se calculan solo donde los 15 modelos y ERSSTv5 tienen mar (período común aplicado al espacio); en el resto quedan NaN.
- `tod_modelo(number, escenario, variable, estacion, lat, lon)`: ToD,
  con `variable` = sst o rsst; además `tod_modelo_mediana` y
  `tod_frac_detecta`.
- `tod_obs(inicio, variable, estacion, lat, lon)`: ToD de ERSSTv5 desde
  1921 y desde 1960.

NaN = no emerge o no se detecta (o tierra).

## `mapas_senal_ruido.nc` (r08b)

TSM anual, por punto de grilla, solo donde los 15 modelos tienen mar:

- `ruido(anio_ruido, lat, lon)`: √V del conjunto en 2025 y 2098 (°C).
- `senal(anio_senal, lat, lon)`: G, media de los 15 modelos y los 3
  escenarios (ref. 1985–2014), en 2050 y 2098 (°C).
- `senal_escenario(escenario, anio_senal, lat, lon)`: la misma media por
  escenario.

## `uncert_cmip/<tri>/<per>_tos_<modelo>_ssp<XXX>.nc` (r09)

Entrada para github.com/Japq91/uncert_cmip: un valor por año, 1951–2098
(período común: todos los archivos con los mismos años), historical +
escenario, lat de sur a norte, lon en −180..180. Ver `scripts_e4/README.md` (verificación).

## `inventario_productos.csv` (r10)

Cada archivo de `data/processed/` (E1–E4) con tamaño, SHA-256 y script
de origen. `paquete_datos_e1-e4.tar.gz` (opcional) contiene E2–E4, sin
`masked/`.
