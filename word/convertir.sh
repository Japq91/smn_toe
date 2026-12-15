#!/usr/bin/env bash
# Convierte un informe LaTeX (E1, E2, E3, ...) a Word (.docx) editable.
#
#   word/convertir.sh e2_informe/informe_e2.tex            # .docx + verificacion
#   word/convertir.sh e3_informe/informe_e3.tex --sin-pdf  # solo el .docx
#
# Herramientas (este directorio, versionado): tools/, filtros/, estilos/.
# Salidas (no versionadas) en <carpeta del .tex>/word/:
#   <nombre>.docx, src/, figs/, estilos/reference.docx, verificacion/
# Variables opcionales:
#   FIGURAS=<dir>  figuras del informe (por defecto <carpeta del .tex>/figuras)
#   SALIDA=<dir>   carpeta de salida   (por defecto <carpeta del .tex>/word)
#
# No modifica los originales. Lo que el script no puede convertir lo anuncia
# como "AVISO" y se repite al final.
#
# Requisitos (ver README.md):
#   - pandoc + poppler: conda create -n pandoc_word -c conda-forge pandoc pandoc-crossref poppler
#   - pdflatex (TeX Live), solo si el informe tiene figuras TikZ
#   - LibreOffice (solo para la verificacion en PDF)
set -euo pipefail

HERR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"   # word/ (herramientas)

TEX_ARG="" ; OPC=""
for a in "$@"; do
  case "$a" in
    --sin-pdf) OPC="--sin-pdf" ;;
    -h|--help) sed -n '2,20p' "${BASH_SOURCE[0]}"; exit 0 ;;
    *) TEX_ARG="$a" ;;
  esac
done
TEX_ARG="${TEX_ARG:-${TEX:-}}"
[[ -n "$TEX_ARG" ]] || { echo "Uso: $0 <informe.tex> [--sin-pdf]" >&2; exit 1; }
[[ -f "$TEX_ARG" ]] || { echo "ERROR: no existe $TEX_ARG" >&2; exit 1; }
TEX="$(cd "$(dirname "$TEX_ARG")" && pwd)/$(basename "$TEX_ARG")"
DIR_TEX="$(dirname "$TEX")"
FIGURAS="${FIGURAS:-$DIR_TEX/figuras}"
AQUI="${SALIDA:-$DIR_TEX/word}"                 # carpeta de trabajo y salida
mkdir -p "$AQUI"; AQUI="$(cd "$AQUI" && pwd)"
NOMBRE="$(basename "$TEX" .tex)"
SALIDA="$AQUI/$NOMBRE.docx"
PDF_ORIGINAL="${TEX%.tex}.pdf"

CONDA_ENV="${CONDA_ENV:-$HOME/.conda/envs/pandoc_word}"
PANDOC="${PANDOC:-$CONDA_ENV/bin/pandoc}"
PDFTOPPM="${PDFTOPPM:-$CONDA_ENV/bin/pdftoppm}"
PDFTOCAIRO="${PDFTOCAIRO:-$CONDA_ENV/bin/pdftocairo}"
SOFFICE="${SOFFICE:-$(ls -d "$HOME"/opt/lo_root/opt/libreoffice*/program/soffice 2>/dev/null | head -1)}"
PYTHON="${PYTHON:-python3}"

error() { echo "ERROR: $*" >&2; exit 1; }

[[ -f "$TEX" ]] || error "no existe $TEX (variable TEX)"
[[ -d "$FIGURAS" ]] || error "no existe la carpeta de figuras $FIGURAS (variable FIGURAS)"
for b in "$PANDOC" "$PDFTOPPM" "$PDFTOCAIRO"; do
  [[ -x "$b" ]] || error "falta $b. Instalar con: conda create -n pandoc_word -c conda-forge pandoc poppler (o variable CONDA_ENV)"
done

TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
AVISOS="$TMP/avisos.txt"; : > "$AVISOS"

echo "== 1. Copias de trabajo"
rm -rf "$AQUI/src" "$AQUI/figs"
mkdir -p "$AQUI/src" "$AQUI/figs" "$AQUI/verificacion" "$AQUI/estilos"
cp -rL "$FIGURAS/." "$AQUI/figs/"   # -L: las figuras suelen ser enlaces a figures/
# figuras en PDF -> PNG de 200 dpi (prep.py cambia la extension en el .tex)
while IFS= read -r -d '' f; do
  "$PDFTOPPM" -png -r 200 -singlefile "$f" "${f%.pdf}"
done < <(find "$AQUI/figs" -name '*.pdf' -print0)

echo "== 2. .tex aplanado y adaptado para pandoc (src/informe.tex, src/word.json)"
"$PYTHON" "$HERR/tools/prep.py" "$TEX" "$AQUI/src/informe.tex" 2> >(tee -a "$AVISOS" >&2)

echo "== 3. Figuras TikZ -> PNG (200 dpi) y SVG"
shopt -s nullglob
for t in "$AQUI"/src/tikz_*.tex; do
  command -v pdflatex >/dev/null || error "el informe tiene figuras TikZ y falta pdflatex"
  n="$(basename "$t" .tex)"
  cp "$t" "$TMP/$n.tex"
  (cd "$TMP" && pdflatex -interaction=nonstopmode -halt-on-error "$n.tex" >/dev/null) \
    || error "no compila la figura TikZ $t (ver $TMP/$n.log; suele faltar un \\usetikzlibrary o un \\definecolor del preambulo)"
  "$PDFTOPPM" -png -r 200 -singlefile "$TMP/$n.pdf" "$AQUI/figs/$n"
  "$PDFTOCAIRO" -svg "$TMP/$n.pdf" "$AQUI/figs/$n.svg"
  echo "   $n.png"
done
shopt -u nullglob

echo "== 4. Plantilla de estilos (estilos/reference.docx)"
"$PANDOC" -o "$TMP/ref_pandoc.docx" --print-default-data-file reference.docx
"$PYTHON" "$HERR/tools/plantilla.py" "$TMP/ref_pandoc.docx" "$AQUI/estilos/reference.docx"

echo "== 5. pandoc LaTeX -> docx"
# Sin --toc: pandoc pondria el indice ANTES de la portada. El filtro
# informe.lua inserta tras la portada un campo TOC nativo de Word
# (\o "1-3"), mas los indices de figuras y de cuadros.
# --verbose: pandoc informa de los comandos LaTeX que se salta.
(cd "$AQUI" && "$PANDOC" src/informe.tex --metadata-file=src/informe.yaml \
    --from latex --to docx --verbose \
    --resource-path="$AQUI" \
    --number-sections \
    --reference-doc=estilos/reference.docx \
    --lua-filter="$HERR/filtros/informe.lua" \
    --citeproc \
    --bibliography=src/referencias.bib \
    --csl="$HERR/estilos/plainnat-corchetes.csl" \
    --lua-filter="$HERR/filtros/post_citas.lua" \
    -o "$TMP/pandoc.docx") 2> "$TMP/pandoc.log" || { cat "$TMP/pandoc.log" >&2; error "pandoc fallo (mensajes arriba)"; }
grep -E "AVISO|\[WARNING\]" "$TMP/pandoc.log" | tee -a "$AVISOS" >&2 || true
grep -E "informe.lua\] figuras" "$TMP/pandoc.log" || true
# comandos LaTeX que pandoc no entendio (se pierden en el Word)
grep -oE "Skipped '[^']*'" "$TMP/pandoc.log" | sort | uniq -c | grep -vE "\\\\(usepackage|hypersetup|geometry|setlength|renewcommand|pagestyle|fancy|urlstyle|graphicspath|usetikzlibrary|hyphenpenalty|exhyphenpenalty|emergencystretch|headrulewidth|small|centering|noindent|newcolumntype|captionsetup|setlist|endfoot|endhead|textwidth|linewidth|hfill|vspace|vfill|rule|bfseries|tiny|scriptsize|footnotesize|normalsize|large|Large|LARGE|huge|Huge)" \
  | sed 's/^/   AVISO (pandoc): se omitio /' | tee -a "$AVISOS" >&2 || true

echo "== 6. Encabezado, numeracion de paginas y campos"
"$PYTHON" "$HERR/tools/postproc.py" "$TMP/pandoc.docx" "$SALIDA" "$AQUI/src/word.json"
echo "   -> $SALIDA"

if [[ "$OPC" != "--sin-pdf" ]]; then
  echo "== 7. Verificacion: docx -> PDF (LibreOffice) y comparacion con el PDF original"
  [[ -x "$SOFFICE" ]] || error "falta LibreOffice (variable SOFFICE); usar --sin-pdf para generar solo el .docx"
  [[ -f "$PDF_ORIGINAL" ]] || error "no existe $PDF_ORIGINAL: compilar primero el LaTeX (o usar --sin-pdf)"
  # el PDF original debe estar al dia: si algun .tex o .bib es mas reciente
  # (con 1 min de margen: un git checkout los escribe a la vez), avisar
  recientes="$(find "$DIR_TEX" -maxdepth 2 \( -name '*.tex' -o -name '*.bib' \) -newermt "@$(( $(stat -c %Y "$PDF_ORIGINAL") + 60 ))" 2>/dev/null | head -3)"
  if [[ -n "$recientes" ]]; then
    echo "   AVISO: el PDF original es mas antiguo que: $(echo $recientes); recompilar el LaTeX, o la comparacion mostrara diferencias falsas" | tee -a "$AVISOS" >&2
  fi
  # Python de LibreOffice (trae uno): actualiza indice y campos y exporta
  "$(dirname "$SOFFICE")/python" "$HERR/tools/lo_pdf.py" "$SOFFICE" "$SALIDA" \
    "$AQUI/verificacion/$NOMBRE.pdf" "$TMP/lo_perfil"
  "$PYTHON" "$HERR/tools/verificar.py" "$PDF_ORIGINAL" \
    "$AQUI/verificacion/$NOMBRE.pdf" "$SALIDA" "$CONDA_ENV/bin/pdftotext" \
    | tee "$AQUI/verificacion/verificacion.txt" || echo "   AVISO: la verificacion encontro diferencias (ver verificacion/verificacion.txt)" >> "$AVISOS"
fi

if [[ -s "$AVISOS" ]]; then
  echo
  echo "== Resumen de avisos (revisar antes de entregar el .docx)"
  sort -u "$AVISOS"
else
  echo
  echo "== Sin avisos."
fi
