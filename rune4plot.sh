#!/usr/bin/env bash
# Figuras del Entregable 4: corre los scripts de graficos
# scripts_e4/plot<codigo>_<nombre>.py, en orden, sobre lo que rune4.sh ya
# dejo en data/processed/e4/. El codigo es el numero de la figura en el
# informe (e4_informe/informe_e4.tex):
#   cuerpo  01..12   plot05_mapas_toe.py         -> figures/e4/e4_05_mapas_toe.png (Figura 5)
#   anexo   A01..A13 plotA01_series_modelos.py   -> figures/e4/e4_A01_series_modelos.png (Figura A1)
#
# Uso: bash rune4plot.sh [DESDE] [HASTA]
#   - Sin args: todas las figuras (01 ... A13).
#   - Con args: rango por codigo de figura, inclusive:
#       bash rune4plot.sh 05          -> solo la Figura 5
#       bash rune4plot.sh 01 12       -> las del cuerpo
#       bash rune4plot.sh A           -> todas las del anexo
#       bash rune4plot.sh A03 A05     -> A3..A5
#
# Salida: figures/e4/e4_<codigo>_<nombre>.png y copia en e4_informe/figuras/
# (la que usara informe_e4.tex). Log en logs/plots_e4.log. Una figura que
# falla no corta las demas; al final se listan las que fallaron y el script
# sale con error si hubo alguna.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
mkdir -p logs e4_informe/figuras

# Argumentos leidos ANTES de activar conda (ver rune2plot.sh).
DESDE="${1:-01}"
HASTA="${2:-$DESDE}"
[ "$#" -eq 0 ] && HASTA="ZZ"

set +eu
if command -v conda >/dev/null 2>&1 && [ "$(basename "${CONDA_PREFIX:-}")" != "smn_toe" ]; then
    eval "$(conda shell.bash hook 2>/dev/null)" || true
    if conda env list 2>/dev/null | grep -qE '(^|[[:space:]])smn_toe([[:space:]]|$)'; then
        conda activate smn_toe 2>/dev/null || true
    fi
fi
set -eu
if [ -n "${CONDA_PREFIX:-}" ]; then
    export PATH="$CONDA_PREFIX/bin:$PATH"
fi
export PYTHONNOUSERSITE=1
export MPLBACKEND=Agg

LOG_FILE="logs/plots_e4.log"
CODIGO='^(A|A?[0-9]{2}|ZZ)$'
if ! [[ "$DESDE" =~ $CODIGO && "$HASTA" =~ $CODIGO ]]; then
    echo "DESDE/HASTA deben ser codigos de figura (ej. 05, A, A03), se recibio: desde='$DESDE' hasta='$HASTA'" >&2
    exit 1
fi
export LC_ALL=C   # orden ASCII: 01 < 09 < A < A01 < A11

if [ ! -f data/processed/e4/particion.csv ] || [ ! -f data/processed/e4/mapas_toe_tod.nc ]; then
    echo "Faltan resultados de E4 en data/processed/e4/ -- correr primero: ./rune4.sh" >&2
    exit 1
fi

echo "== rune4plot.sh: $(date '+%Y-%m-%d %H:%M:%S') (plots $DESDE..$HASTA) ==" | tee -a "$LOG_FILE"

FALLIDOS=()
for script in scripts_e4/plot[0-9A][0-9]*_*.py; do
    base=$(basename "$script" .py)
    code=$(echo "$base" | sed -E 's/^plot(A?[0-9]{2})_.*/\1/')
    [ "$code" = "00" ] && continue   # plot00_comun_e4.py: helpers, no es una figura
    # code >= DESDE y (code <= HASTA o code empieza con HASTA: "A" abarca A01..A11)
    [[ "$code" < "$DESDE" ]] && continue
    [[ "$code" > "$HASTA" && "$code" != "$HASTA"* ]] && continue
    echo "== $(basename "$script") ==" | tee -a "$LOG_FILE"
    if python3 "$script" 2>&1 | tee -a "$LOG_FILE"; then
        png="e4_${base#plot}.png"
        cp "figures/e4/$png" "e4_informe/figuras/$png"
    else
        FALLIDOS+=("$(basename "$script")")
        echo "  (fallo $(basename "$script") -- revisar el aviso arriba)" | tee -a "$LOG_FILE"
    fi
done

if [ "${#FALLIDOS[@]}" -gt 0 ]; then
    echo "== rune4plot.sh terminado con ${#FALLIDOS[@]} figura(s) fallida(s): ${FALLIDOS[*]} ==" | tee -a "$LOG_FILE"
    exit 1
fi
echo "== rune4plot.sh terminado: figuras en figures/e4/ (copia en e4_informe/figuras/) ==" | tee -a "$LOG_FILE"
