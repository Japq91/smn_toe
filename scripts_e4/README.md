# scripts_e4/

Código del Entregable 4 (actividades d y e del TdR): partición de la
incertidumbre de la TSM proyectada en Niño 3.4 y Niño 1+2 (variabilidad
interna, modelos y escenarios), relación señal/incertidumbre total, tiempo de
emergencia (TOE) y tiempo de detección (ToD), más el inventario de las
bases de datos del estudio final. El cálculo está en `rXX_*.py`
(`./rune4.sh`). Las figuras irán en scripts `plot<código>_<nombre>.py`
aparte, que solo leerán lo que dejan r01–r10.

Contrato de entrada, de solo lectura:

- `data/processed/e3/series_cajas_1850-2100.nc` (E3, q01): TSM mensual
  de Niño 3.4 y Niño 1+2, historical + escenario.
- `data/processed/masked/tos_<modelo>_<exp>.nc` y `ersstv5_region.nc`
  (E1): solo para la banda tropical 30°S–30°N, que E3 no tiene.
- `data/processed/e2/seleccion_1900-2014.csv` (E2): los 15 modelos.
- `data/processed/e3/{variabilidad_movil_30a, variabilidad_cajas_ref1985-2014,
  eventos_ssp245_1850-2100, cambio_eventos_ref1985-2014}.csv` (E3): para r06.

Salida: solo `data/processed/e4/` (ver su README).

## Métodos

- **M1, partición y TOE**: Szabó y Szépszó (2016), cap. 12, DOI
  10.1007/978-3-319-40157-7_12 (adaptación de Hawkins y Sutton 2009,
  2012; mismo procedimiento que Bruno Ramírez 2023 en Sudamérica):
  polinomio de 4.º orden por modelo, escenario, variable y estación
  (1951–2098, el periodo de Szabó recortado al común de los 15 modelos). El ajuste es la señal y el residuo
  es la variabilidad natural.
  - V(t): varianza de los residuos de todos los modelos y escenarios en
    los 30 años anteriores a t ([t−30, t−1]), con media móvil de 10 años
    hacia atrás (convenciones de `uncert_cmip`, ver abajo).
  - M(t): media sobre escenarios de la varianza entre modelos.
  - S(t): varianza entre escenarios de la media multimodelo.
  - T = V + M + S; STN = G/√T.
  - TOE: primer año en que |G|/√V ≥ κ (Ec. 12.9). κ = 1 es el de Szabó;
    κ = 2, el de "emergencia clara" de Hawkins y Sutton (2012). El
    resultado principal es el del conjunto (G de los 15 modelos y los 3
    escenarios, como Szabó). Como complemento, se calcula por escenario
    y por modelo (cada modelo frente a su propio V).
- **M2, ToD** (Gopika et al. 2024): regresión de la serie sobre el
  índice de calentamiento tropical W(t) en [1951, T] (Gopika et al. usan
  [1921, T]). ToD es el año desde
  el cual la pendiente es significativa (95 %) hasta el final. Se calcula
  para los modelos (hasta 2098) y para ERSSTv5 (hasta 2025).

## Decisiones de método

Todas son constantes de `common_e4.py`:

- **Conjunto y escenarios**: los 15 modelos de E2 y los tres SSP.
  r01–r02 se calculan para los 40 (quedan en la base de datos), pero el
  análisis usa los 15. No hay prueba de sensibilidad de escenarios ni de
  conjunto de modelos (decisión del proyecto).
- **Referencia**: 1951–1980, la única (decisión del usuario,
  22-12-2026; antes 1985–2014 principal y 1951–1980 en paralelo). Son
  los primeros 30 años del ajuste; con ella el TOE, la variabilidad natural observada y
  el ToD se miden desde 1951. No es la regla de Szabó y Szépszó (los 30
  años previos a los escenarios, que con CMIP6 darían 1985–2014): con
  1951–1980 la señal incluye el calentamiento ya ocurrido y el TOE sale
  antes. La referencia solo cambia ΔT, M y S; el ajuste y V no dependen
  de ella.
- **Solo datos comunes a los 15 modelos** (`common_e4.COMUN`, decisión del
  25-11-2026). En el tiempo: IITM-ESM empieza en 1901 y no tiene 2100 (ni
  2099 en SSP3-7.0), así que el período común es 1901–2098; r02, r05 y r08
  cortan si falta algún año. En el espacio (mapas): solo los puntos donde
  los 15 modelos y ERSSTv5 tienen mar. Es lo mismo que hace `uncert_cmip`.
- **Ajuste en 1951–2098**: el período de Szabó (1951–2100) recortado al
  común. "No emerge" significa "no emerge antes de 2098".
- **ToD solo con datos desde 1951** (decisión del usuario, 23-12-2026):
  anomalías respecto de 1951–1980 (Gopika et al. usan 1891–1950; la base
  solo cambia la constante de la regresión) y el índice W ajustado con un
  polinomio de 4.º grado desde 1951, sin el "zero padding" 1861–1920 del
  artículo. W es suave a propósito: deja fuera los Niños del promedio
  tropical y conserva el calentamiento forzado.
- **Estaciones**: promedio anual y los trimestres DJF, MAM, JJA y SON. DJF
  se asigna al año de enero, y un trimestre con un mes faltante queda NaN.
- **Variables**: TSM de Niño 3.4 y Niño 1+2, y TSM relativa (caja menos
  30°S–30°N, la "RSST" de Gopika et al.). Se usa la banda 30°S–30°N de
  Gopika et al.; el RONI de E2/E3 usa 20°S–20°N.
- **Varianzas**: M y S poblacionales (ddof = 0, como np.var en Hawkins y
  Sutton). Con tres escenarios importa: ddof = 1 daría S 1.5 veces mayor.
- **Año del TOE**: el primer cruce (`toe_primero`, definición literal de
  Szabó, constante `TOE_COLUMNA`). El "sostenido" (desde el cual ya no
  vuelve a bajar de κ) se guarda como control: coincide en el 99.7 % del
  conjunto (en todas las cajas salvo Niño 1+2 relativa con SSP2-4.5) y en
  el 98.9 % de los casos por modelo. Como el primer V es de 1990, un TOE
  de 1990 significa "1990 o antes".
- **Variabilidad natural observada** (única sensibilidad): V(t) reescalado por
  V_ERSSTv5 / V_modelos. Ambas varianzas son del residuo del polinomio
  ajustado en 1951–2025: con 75 años el polinomio absorbe más que con
  150, así que se comparan en el mismo periodo. Motivo: E2 mostró
  variabilidad débil de los modelos en Niño 1+2. El TOE se presenta
  siempre como el par "variabilidad natural de los modelos / variabilidad natural observada", como un
  rango de años (`resumen_toe_rango.csv`).
- **ToD, desviaciones de la fórmula publicada** (r00 mide las dos primeras):
  1. n_eff con el producto de autocorrelaciones residuo × W (Bretherton
     et al. 1999) en vez de r², porque W es suave. Con ruido AR(1), la
     fórmula literal da 6–12 % de falsas detecciones frente al 5 %
     nominal; la adoptada, 4–8 %.
  2. Dirección de la prueba fija de antemano: una cola (calentamiento)
     para la TSM y dos colas para la TSM relativa. Elegirla por el signo
     observado duplica las falsas detecciones.
  3. Regresión desde 1951 y no desde 1921, en los modelos y en ERSSTv5
     (`TOD_INICIO`, decisión del usuario, 22-12-2026): el mismo periodo
     del TOE, sin los datos observados anteriores a 1950. Con menos años
     la detección llega más tarde. Sin inicios alternativos.
- **ToD de los trimestres**: usa el W anual (W representa el
  forzamiento, no la estación).
- **"No emerge"** (NaN): en las medianas entre modelos de r07 cuenta como
  un año posterior a 2098 (censura) y no se descarta.

## Verificación contra `uncert_cmip`

`uncert_cmip` (github.com/Japq91/uncert_cmip) es la implementación de
referencia del equipo para la partición y el TOE por punto de grilla.
`common_e4` sigue sus convenciones:

- V en [t−30, t−1].
- Media móvil de 10 años hacia atrás.
- ddof = 0.
- Cruce estricto del umbral (> κ).
- M, S y G con ddof = 0.

r09 exporta los datos en su formato. Verificación hecha el 2026-11-25
(anual, 15 modelos × 3 SSP, referencia 1985–2014, 4231 puntos de
océano): `01_uncertainty.py` y `common_e4` dan los mismos V, M, S y
G/√V, con diferencias relativas de ~10⁻⁵ (float32). El año del TOE es
idéntico en 4229 de 4231 puntos (κ = 1) y en 4228 (κ = 2); los demás
son empates en el umbral.

Para correr `uncert_cmip` con estos datos hay que hacer dos cosas:

1. Agregar `'tos'` a `temp_vars` en `01_uncertainty.py`, y a la lista
   de variables válidas en `02_grafica.py` y `00_procesa.sh` (o
   exportar con `--var=tas`).
2. Elegir la referencia en `ref_ini, ref_end`.

Diferencias que quedan: `uncert_cmip` reporta desde 2020 ("2020" = ya
emergió en 2020 o antes), mientras que r04/r08 dan el año real desde
1990. Sus figuras están fijas en tierra peruana, así que no sirven para
la TSM; las figuras del E4 salen de `plot*.py`.

## Scripts

| Paso | Script | Qué hace |
|---|---|---|
| r00 | `r00_prueba_metodos.py` | Prueba las funciones de `common_e4` con series sintéticas de respuesta conocida; si falla, `rune4.sh` corta |
| r01 | `r01_series_anuales.py` | Series anuales y trimestrales (modelos y ERSSTv5) |
| r02 | `r02_ajuste_polinomial.py` | Señal (polinomio), residuo y ΔT respecto de 1951–1980 |
| r03 | `r03_particion.py` | V, M, S, T, G, fracciones, STN; variabilidad natural observada |
| r04 | `r04_stn_toe.py` | TOE del conjunto y por modelo |
| r05 | `r05_tod.py` | ToD de los modelos y de ERSSTv5, regresión desde 1951 |
| r06 | `r06_ruido_enso.py` | Variabilidad interna frente a dispersión entre modelos en Δσ y en eventos (compromiso de E3) |
| r07 | `r07_resumen.py` | Tablas resumen, contraste M1–ToD, hipótesis Niño 1+2 frente a Niño 3.4 |
| r08 | `r08_mapas.py` | Mapas del año de emergencia (M1) y de detección (ToD) por punto de grilla, como Gopika et al.; modelos y ERSSTv5; solo donde los 15 modelos tienen mar (~55 min) |
| r08b | `r08b_mapas_senal_ruido.py` | Mapas de la señal G (2050, 2098) y de la variabilidad natural √V (2025, 2098) del conjunto, los controles del TOE de la Fig. 4c-d de Gopika (~1 min) |
| r09 | `r09_exporta_uncert_cmip.py` | Exporta la TSM al formato de entrada de `uncert_cmip` |
| r10 | `r10_inventario.py` | Inventario con SHA-256 de `data/processed/` (E1–E4); `--paquete` arma el .tar.gz |

```
./rune4.sh                 # r00..r10 (~60 min; r08 es lo lento)
./rune4.sh r03 r07         # rehace desde la partición
R10_PAQUETE=1 ./rune4.sh r10
```

## Figuras

Cada figura sale de su propio script, `plot<código>_<nombre>.py`, que solo lee `data/processed/e4/` y guarda `figures/e4/e4_<código>_<nombre>.png`. El código es el número (provisional) de la figura en el informe: `01`–`09` las del cuerpo y `A01`–`A15` las del anexo. `rune4plot.sh` las corre en orden y las copia a `e4_informe/figuras/`. Lo común (cargas, colores, mapas, escala del año) está en `plot00_comun_e4.py`.

Estilo tomado de `uncert_cmip` (`02_grafica.py`, `03_series_modelos.py`):
- mapas del año con la escala discreta `turbo` cada 5 años (etiqueta en cada clase), abierta en los dos extremos; en los mapas de años (Figuras 5, 7, 8, A3, A4 y A12) la escala se ajusta a los años presentes (percentiles 2–98, como `robust=True` de xarray), con clases de 5 años si dan al menos 11 niveles, si no de 4, de 2 o de 1 año, siempre en años enteros (`niveles_robustos`), y los puntos sin emergencia o sin detección van en blanco; antes: punta de arriba de la barra = no emerge (o no se detecta) antes de 2098; punta de abajo = antes de 1995 (TOE) o de 1940 (ToD). Cubren toda la franja 30°S–30°N (0–360°, como Gopika et al.) y llevan un recuadro de la costa del Perú (93°W–68°W), como los de `uncert_cmip`;
- fracción de la incertidumbre en área apilada (%), con sus colores: modelo azul, escenario rojo, variabilidad interna amarillo;
- series de cada modelo con un color fijo por modelo y el mismo eje en los tres escenarios.

| Código | Script | Contenido |
|---|---|---|
| 01 | `plot01_senal_cajas.py` | ΔT por escenario (media y p10–p90) y ERSSTv5, referencia 1951–1980 |
| 02 | `plot02_pluma_incertidumbre.py` | Como Hawkins y Sutton (2011) Fig. 2: incertidumbre total (90 %) de ΔT alrededor de la media del conjunto, en bandas de variabilidad interna, modelo y escenario; histórico en gris y ERSSTv5 |
| 03 | `plot03_fraccion_incertidumbre.py` | Fracción M, S, V (área apilada) y borde de V con variabilidad natural observada |
| 04 | `plot04_cociente_senal_ruido.py` | \|G\|/√V con las dos estimaciones de la variabilidad natural, κ = 1 y 2, TOE |
| 05 | `plot05_mapas_toe.py` | Mapa del TOE (conjunto), las dos estimaciones de la variabilidad natural y su diferencia en años, con recuadro del Perú |
| 06 | `plot06_mapas_fracciones.py` | Mapas de fV, fM, fS (filas) en 2050 y 2090 (columnas) |
| 07 | `plot07_mapas_tod.py` | Como Gopika Fig. 4: mapas de la mediana del ToD y de la emergencia por modelo, ToD de ERSSTv5; achurado donde ≥ 80 % de los pares ya ocurrió en 2025 |
| 08 | `plot08_ilustracion_toe_tod.py` | Como Gopika Fig. 2: emergencia con los 15 modelos (señal y variabilidad natural del conjunto, TOE con las dos estimaciones de la variabilidad natural) y detección con los 45 pares (mediana de la señal en [1951, T], de la significancia y del ToD); mapas del TOE del conjunto y de la mediana del ToD |
| 09 | `plot09_histogramas_toe_tod.py` | Como Gopika Figs. 5c-d y 8b: histogramas del ToD y de la emergencia de los 45 pares con % acumulado |
| A01 | `plotA01_series_modelos.py` | Series anuales de los 15 modelos (puntos por escenario) y su media; ERSSTv5 |
| A02 | `plotA02_fraccion_trimestres.py` | Figura 3 por trimestre |
| A03 | `plotA03_mapas_toe_trimestres.py` | Figura 5 por trimestre |
| A04 | `plotA04_mapas_toe_kappa2.py` | Figura 5 con κ = 2 |
| A05 | `plotA05_toe_por_modelo.py` | Complemento: año de emergencia de cada modelo (Hawkins y Sutton 2012) |
| A06 | `plotA06_ruido_observado.py` | V_ERSSTv5 / V_modelos: mapa y por caja y estación |
| A07 | `plotA07_tsm_relativa.py` | Figura 4 para la TSM relativa |
| A08 | `plotA08_ruido_interno_eventos.py` | Variabilidad interna frente a dispersión entre modelos de los cambios del E3 |
| A09 | `plotA09_pvalor_tod_obs.py` | Valor p de la regresión de ERSSTv5 según el año final |
| A10 | `plotA10_indice_calentamiento.py` | Como Gopika Fig. 1a: calentamiento medio 30°S–30°N, modelos y ERSSTv5 |
| A11 | `plotA11_pluma_decadal.py` | La Figura 2 con la variabilidad interna de medias de 10 años, como el original de Hawkins y Sutton (solo para comparar; el TOE usa la V anual) |
| A12 | `plotA12_mapas_como_gopika.py` | Como Gopika Fig. 4: ToD y emergencia de los modelos, variabilidad natural (2025) y señal (2098) del conjunto, ToD de ERSSTv5 y emergencia con variabilidad natural observada |
| A13 | `plotA13_tod_trimestres.py` | ToD por estación con los 45 pares juntos (una caja por estación, como el TOE del conjunto), ERSSTv5, contraste con el TOE del conjunto con las dos estimaciones de la variabilidad natural |
| A14 | `plotA14_dispersion_toe_tod.py` | Como Gopika Fig. 3a: ToD frente a emergencia por punto de grilla y en las cajas |
| A15 | `plotA15_area_detectada.py` | Como Gopika Fig. 3c-d: % del área 30°S–30°N ya detectada o emergida, según el año |

El TOE del informe es el del conjunto (Szabó y Szépszó). El de cada modelo (A05, las Figuras 7–9 y A14–A15) es un complemento: muestra la dispersión entre modelos, da los pares para la prueba de la hipótesis del E1 y es el que se compara con el ToD, porque Gopika et al. comparan ToD y ToE modelo por modelo. El ToE observado de Gopika no tiene equivalente con Szabó (necesita el conjunto de modelos).

```
bash rune4plot.sh          # todas
bash rune4plot.sh 05       # solo la Figura 5
bash rune4plot.sh A        # las del anexo
```
