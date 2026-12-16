#!/usr/bin/env bash
# Prueba rapida de los entregables E1-E4 y del estudio final, sin
# recalcular todo: comprueba que el codigo corre y que los resultados no
# cambian. Necesita los datos ya generados (data/processed/...).
#
#   1. Sintaxis: compila todos los .py y revisa todos los .sh (bash -n).
#   2. Pasos cortos de cada pipeline, sobre los datos reales:
#        E1  run.sh 07 07          (inventario)
#        E2  rune2.sh p09 y p11    (skill score y seleccion; p10, el filtro
#            de eventos con permutaciones, tarda ~7 min y no se incluye)
#        E3  rune3.sh q10 q11      (resumen multimodelo, conjunto)
#        E4  rune4.sh r00 r00      (prueba de los metodos con series sinteticas)
#            rune4.sh r03 r04, r07 y r05_tod.py variantes
#      Antes y despues se toman sumas SHA-256 de data/processed/e2, e3 y e4:
#      si un paso cambia un resultado, la prueba lo informa.
#   3. Algunas figuras de cada entregable (rune2plot / rune3plot / rune4plot).
#   4. Compila los informes LaTeX (E2, E3, E4, estudio final y documento
#      tecnico) y la presentacion del E4.
#
# Uso: bash prueba_rapida.sh        (unos 10 minutos)
# Sale con error si algo falla; el detalle queda en logs/prueba_rapida.log.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
mkdir -p logs
LOG=logs/prueba_rapida.log
: > "$LOG"
FALLAS=()
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

paso () {   # paso <nombre> <comando...>
    local nombre=$1; shift
    local t0=$SECONDS
    if "$@" >>"$LOG" 2>&1; then
        printf '  ok     %-45s (%d s)\n' "$nombre" $((SECONDS - t0))
    else
        printf '  FALLA  %-45s (ver %s)\n' "$nombre" "$LOG"
        FALLAS+=("$nombre")
    fi
}

sumas () { find data/processed/e2 data/processed/e3 data/processed/e4 -type f \
               \( -name '*.csv' -o -name '*.nc' \) -print0 | sort -z | xargs -0 sha256sum; }

echo "== Prueba rapida: $(date '+%Y-%m-%d %H:%M:%S') =="

echo "1. Sintaxis"
compilar () {
    python3 - <<'EOF'
import glob, sys
fs = [f for p in ("scripts/*.py", "scripts_e2/*.py", "scripts_e3/*.py", "scripts_e4/*.py",
                  "word/tools/*.py", "e*_informe/*.py", "e*_informe/info/*.py") for f in glob.glob(p)]
mal = []
for f in fs:
    try:
        compile(open(f, encoding="utf-8").read(), f, "exec")
    except SyntaxError as e:
        mal.append(f"{f}: {e}")
print(f"{len(fs)} archivos .py")
sys.exit("\n".join(mal) if mal else 0)
EOF
}
paso "compilar .py" compilar
paso "bash -n *.sh" bash -c 'for f in *.sh scripts/*.sh word/*.sh; do bash -n "$f" || exit 1; done'

echo "2. Pasos de cada pipeline"
sumas > "$TMP/antes.txt"
paso "E1 run.sh 07 (inventario)" ./run.sh 07 07
paso "E2 rune2.sh p09" ./rune2.sh p09 p09
paso "E2 rune2.sh p11" ./rune2.sh p11 p11
paso "E3 rune3.sh q10-q11" ./rune3.sh q10 q11
paso "E4 rune4.sh r00 (series sinteticas)" ./rune4.sh r00 r00
paso "E4 rune4.sh r03-r04" ./rune4.sh r03 r04
paso "E4 rune4.sh r07" ./rune4.sh r07 r07
paso "E4 r05_tod.py variantes" python3 scripts_e4/r05_tod.py variantes
sumas > "$TMP/despues.txt"
if diff -q "$TMP/antes.txt" "$TMP/despues.txt" >/dev/null; then
    echo "  ok     resultados de E2-E4 identicos antes y despues"
else
    echo "  FALLA  estos resultados cambiaron:"
    diff "$TMP/antes.txt" "$TMP/despues.txt" | grep '^>' | awk '{print "           " $3}'
    FALLAS+=("resultados cambiaron")
fi

echo "3. Figuras"
paso "E2 figuras 07" bash rune2plot.sh 07
paso "E3 figuras 01-02" bash rune3plot.sh 01 02
paso "E4 figuras 01-04" bash rune4plot.sh 01 04
paso "E4 figuras A05" bash rune4plot.sh A05

echo "4. Informes y presentacion"
export PATH="$HOME/texlive/2025/bin/x86_64-linux:$PATH"
latex () { (cd "$(dirname "$1")" && latexmk -pdf -interaction=nonstopmode -halt-on-error "$(basename "$1")" \
            && ! grep -q 'undefined' "$(basename "${1%.tex}").log"); }
for tex in e2_informe/informe_e2.tex e3_informe/informe_e3.tex e4_informe/informe_e4.tex \
           eF_informe/estudio_final.tex eF_informe/documento_tecnico.tex; do
    paso "LaTeX $tex" latex "$tex"
done
paso "presentacion y cartillas E4" python3 e4_informe/construir_presentacion_e4.py

echo
if [ ${#FALLAS[@]} -eq 0 ]; then
    echo "Todo bien."
else
    echo "Fallaron: ${FALLAS[*]}"
    exit 1
fi
