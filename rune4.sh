#!/usr/bin/env bash
# Orquestador del Entregable 4 (actividades d y e del TdR: particion de
# la incertidumbre, relacion senal-ruido, tiempo de emergencia (TOE) y
# tiempo de deteccion (ToD) de la TSM en Nino 3.4 y Nino 1+2; inventario
# de productos del estudio final). Mismo criterio que rune3.sh: unico
# punto de entrada, pasos numerados, log propio. Solo calcula: las
# figuras van aparte.
#
# Uso: ./rune4.sh [STEP_FROM] [STEP_TO]
#   - Sin args: corre r00..r10 completos.
#   - Con args: rango de pasos (ej. ./rune4.sh r03 r07 rehace particion
#     -> TOE -> ToD -> ruido de eventos -> resumenes).
#   Pasos validos: r00 r01 r02 r03 r04 r05 r06 r07 r08 r08b r09 r10
#
# Orden y dependencias entre pasos (ver data/processed/e4/README.md):
#   r00 prueba de metodos con series sinteticas  (si falla, corta todo)
#   r01 series_estacionales_1850-2100.nc  <- e3/series_cajas + masked/ (30S-30N) + ERSSTv5
#   r02 senal_residuo_1951-2098.nc        <- r01
#   r03 particion.csv, senal_escenarios.csv,
#       ruido_obs.csv, ruido_modelos.nc   <- r02
#   r04 toe_conjunto.csv, toe_por_modelo.csv <- r02 + r03
#   r05 tod.csv, tod_pvalores.nc          <- r01
#   r06 ruido_enso.csv                    <- salidas de E3 (q05, q07, q08)
#   r07 resumen_*.csv, contraste_metodos.csv,
#       hipotesis_nino12_nino34.csv       <- r03 + r04 + r05
#   r08 mapas_toe_tod.nc                  <- masked/ + r01 (TOE y ToD por punto de grilla, ~55 min)
#   r08b mapas_senal_ruido.nc             <- masked/ + r01 (senal y ruido por punto de grilla, ~1 min)
#   r09 uncert_cmip/<tri>/*.nc            <- masked/ (formato de entrada de github.com/Japq91/uncert_cmip)
#   r10 inventario_productos.csv          <- todo data/processed/
#       (R10_PAQUETE=1 ./rune4.sh r10 arma ademas el .tar.gz entregable)
#
# Lee unicamente lo que dejaron E1 (data/processed/masked/), E2
# (seleccion de los 15 modelos) y E3 (data/processed/e3/); no reprocesa
# nada de esos entregables.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
mkdir -p logs

# Argumentos leidos ANTES de activar conda (ver rune3.sh).
STEP_FROM="${1:-r00}"
STEP_TO="${2:-r10}"

# Entorno conda: mismo bloque que run.sh / rune3.sh.
set +eu
if command -v conda >/dev/null 2>&1 && [ "$(basename "${CONDA_PREFIX:-}")" != "smn_toe" ]; then
    eval "$(conda shell.bash hook 2>/dev/null)" || true
    if conda env list 2>/dev/null | grep -qE '(^|[[:space:]])smn_toe([[:space:]]|$)'; then
        conda activate smn_toe 2>/dev/null || true
    elif conda env list 2>/dev/null | grep -qE '(^|[[:space:]])e1_smn([[:space:]]|$)'; then
        conda activate e1_smn 2>/dev/null || true
    fi
fi
set -eu
if [ -n "${CONDA_PREFIX:-}" ]; then
    export PATH="$CONDA_PREFIX/bin:$PATH"
fi
export PYTHONNOUSERSITE=1

E3_SERIES="data/processed/e3/series_cajas_1850-2100.nc"
OUT_DIR="data/processed/e4"
LOG_FILE="logs/pipeline_e4.log"

if [ ! -f "$E3_SERIES" ]; then
    echo "Falta $E3_SERIES -- corre ./rune3.sh (Entregable 3) primero." >&2
    exit 1
fi
if ! python3 -c "import numpy, pandas, xarray, netCDF4, scipy, yaml" 2>/dev/null; then
    echo "Al entorno de Python ($(command -v python3)) le faltan dependencias de E4." >&2
    echo "Actualizalo con: conda env update -n smn_toe -f environment.yml" >&2
    exit 1
fi

STEP_ORDER=(r00 r01 r02 r03 r04 r05 r06 r07 r08 r08b r09 r10)

index_of () {
    local target="$1"
    for i in "${!STEP_ORDER[@]}"; do
        if [ "${STEP_ORDER[$i]}" = "$target" ]; then
            echo "$i"
            return
        fi
    done
    echo "-1"
}

FROM_IDX=$(index_of "$STEP_FROM")
TO_IDX=$(index_of "$STEP_TO")
if [ "$FROM_IDX" -lt 0 ] || [ "$TO_IDX" -lt 0 ]; then
    echo "Paso desconocido (recibido: desde='$STEP_FROM' hasta='$STEP_TO'). Pasos validos: ${STEP_ORDER[*]}" >&2
    exit 1
fi

mkdir -p "$OUT_DIR"
echo "== rune4.sh: $(date '+%Y-%m-%d %H:%M:%S') (pasos $STEP_FROM..$STEP_TO) ==" | tee -a "$LOG_FILE"

run_step () {
    local name="$1"; shift
    local idx; idx=$(index_of "$name")
    if [ "$idx" -ge "$FROM_IDX" ] && [ "$idx" -le "$TO_IDX" ]; then
        echo "== Paso $name: $* ==" | tee -a "$LOG_FILE"
        local t0; t0=$(date +%s)
        "$@" 2>&1 | tee -a "$LOG_FILE"
        echo "   ($name: $(( $(date +%s) - t0 )) s)" | tee -a "$LOG_FILE"
    fi
}

run_step r00 python3 scripts_e4/r00_prueba_metodos.py
run_step r01 python3 scripts_e4/r01_series_anuales.py
run_step r02 python3 scripts_e4/r02_ajuste_polinomial.py
run_step r03 python3 scripts_e4/r03_particion.py
run_step r04 python3 scripts_e4/r04_stn_toe.py
run_step r05 python3 scripts_e4/r05_tod.py
run_step r06 python3 scripts_e4/r06_ruido_enso.py
run_step r07 python3 scripts_e4/r07_resumen.py
run_step r08 python3 scripts_e4/r08_mapas.py
run_step r08b python3 scripts_e4/r08b_mapas_senal_ruido.py
run_step r09 python3 scripts_e4/r09_exporta_uncert_cmip.py
if [ "${R10_PAQUETE:-0}" = "1" ]; then
    run_step r10 python3 scripts_e4/r10_inventario.py --paquete
else
    run_step r10 python3 scripts_e4/r10_inventario.py
fi

echo "== rune4.sh terminado: $(date '+%Y-%m-%d %H:%M:%S') -- salidas en $OUT_DIR/ ==" | tee -a "$LOG_FILE"
ls -1 "$OUT_DIR" | tee -a "$LOG_FILE"
