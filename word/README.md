# Informes LaTeX → Word (.docx)

Herramientas comunes para sacar la versión Word editable de los informes (E1, E2, E3, …).
No modifican los originales.

```bash
word/convertir.sh e2_informe/informe_e2.tex            # .docx + verificación
word/convertir.sh e3_informe/informe_e3.tex --sin-pdf  # solo el .docx
```

Salida en `<carpeta del .tex>/word/` (no se versiona, ver `.gitignore`):

```
e2_informe/word/
├── informe_e2.docx           ← el entregable
├── verificacion/             ← PDF del docx (LibreOffice) + verificacion.txt
├── src/  figs/  estilos/     ← copias de trabajo, se regeneran en cada corrida
```

Variables opcionales: `FIGURAS=<dir>` (por defecto `<carpeta del .tex>/figuras`, se
siguen los enlaces simbólicos) y `SALIDA=<dir>` (por defecto `<carpeta del .tex>/word`).
El E1 revisado usa un envoltorio: `e1_informe/revision_e1/build_word/convertir.sh`.

## Organización

```
word/
├── convertir.sh               orquesta los pasos
├── tools/prep.py              .tex aplanado y adaptado + src/word.json
├── tools/plantilla.py         estilos (reference.docx)
├── tools/postproc.py          encabezado, numeración de páginas, updateFields
├── tools/lo_pdf.py            docx → PDF con LibreOffice (verificación)
├── tools/verificar.py         compara conteos con el PDF original
├── filtros/informe.lua        numeración, ecuaciones, portada, índices, anexo, recuadros
├── filtros/post_citas.lua
└── estilos/plainnat-corchetes.csl
```

## Requisitos (ya instalados en esta máquina)
- `conda create -n pandoc_word -c conda-forge pandoc pandoc-crossref poppler`
  (el script usa `~/.conda/envs/pandoc_word`; otra ruta: `CONDA_ENV=...`).
- `pdflatex` (TeX Live), solo si el informe tiene figuras TikZ.
- LibreOffice, solo para verificar. Instalado sin root en `~/opt/lo_root`
  (`tar xzf LibreOffice_*_deb.tar.gz` y `dpkg-deb -x` de cada .deb; otra ruta: `SOFFICE=...`).

## Cómo exportar
1. **Compilar primero el PDF** (`latexmk -pdf informe_eN.tex`). La verificación compara
   contra ese PDF; si un `.tex` o `.bib` es más reciente, el script lo avisa.
2. `word/convertir.sh eN_informe/informe_eN.tex`.
3. Abrir el .docx en Word y aceptar **actualizar los campos** (índice y números de página).

## Flujo
1. Copia las figuras a `figs/`; las que están en PDF pasan a PNG de 200 dpi.
2. `prep.py`:
   - aplana los `\input` y convierte las columnas `L{}`/`\dimexpr` a `p{}`;
   - cambia `\archivo{}` por `\texttt{}`;
   - deja marcadores para la portada, los índices, el anexo y los recuadros;
   - pasa los acentos del .bib a UTF-8.

   También escribe `src/word.json` con la portada, el encabezado, la alineación de las
   columnas, los títulos de los recuadros, los prefijos del anexo y los conteos del .tex.
3. Cada `tikzpicture` se compila aparte → `figs/tikz_N.png`.
4. `plantilla.py` → `estilos/reference.docx` (Calibri 11, A4, tablas tipo booktabs,
   estilos `Recuadro` / `Recuadro titulo`).
5. pandoc + `informe.lua`. El filtro:
   - pone campos SEQ/REF de Word en figuras, cuadros y ecuaciones;
   - arma las ecuaciones OMML numeradas, las subfiguras, la portada y los índices;
   - numera el anexo y arma los recuadros;
   - calcula los anchos de columna.

   Luego `--citeproc` + `post_citas.lua`.
6. `postproc.py`: encabezado, numeración de páginas (portada / i, ii / 1…).
7. Verificación: PDF con LibreOffice y conteos frente al PDF original.

## Qué soporta sin tocar nada
- Texto, secciones, citas `\citet`/`\citep`/`\citealp`, nuevas entradas del .bib.
- Figuras PNG o PDF (también enlaces simbólicos), subfiguras (a)/(b) y TikZ.
- Ecuaciones con `\label`, cuadros con columnas `l c r p{} L{}`, y `\ref` a cualquiera de ellos.
- Portada y encabezado: se leen del `titlepage` y del `\fancyhead`.
- **Anexo**: tras `\appendix`, las secciones se numeran A, A.1, …. Las figuras y cuadros
  toman el prefijo de `\renewcommand{\thefigure}{A\arabic{figure}}` (Figura A1, A2, …), y la
  numeración se reinicia si hay `\setcounter{figure}{0}` (E3).
- **Recuadros** `\newtcolorbox{nombre}{… title={…}}`: el contenido va en un recuadro con borde
  y fondo, y el título en una barra (E2, "En palabras simples").

Supone que las figuras se incluyen como `figuras/...`, la bibliografía con `\bibliography{}`
(natbib) y etiquetas `fig:`, `tab:`, `eq:`, `sec:`.

## Avisos
Lo que el script no puede resolver solo lo anuncia como **AVISO** y lo repite al final.

| Aviso | Qué significa / qué hacer |
|---|---|
| `columna 'X' desconocida` | Tipo de columna de `\newcolumntype`; se trató como texto. Si se usa mucho, traducirlo en `columnas()` de `tools/prep.py`. |
| `el .tex tiene N cuadros y el Word M` | pandoc perdió algo. Buscar la macro que lo rompe (avisos `se omitio`). |
| `se omitio … Skipped '\comando'` | pandoc ignoró ese comando. Inofensivo si es de formato (`\cmidrule`, `\begingroup`, `\selectlanguage`, opciones de `enumitem`). |
| `no hay \pagenumbering{arabic}` | Normal en E2/E3: la parte preliminar es lo anterior al primer `\section`. |
| `hay N cuadros pero solo M con \label{tab:...}` | Los cuadros sin etiqueta `tab:` no se numeran. |
| `el PDF original es mas antiguo que …` | Recompilar el LaTeX antes de verificar. |
| `la verificacion encontro diferencias` | Ver `verificacion/verificacion.txt` (líneas `DIFERENTE`). |

Falso positivo conocido: en E2, el encabezado de cuadro "Puesto (40)" se cuenta como una
ecuación "(40)". El Word tiene las 6 ecuaciones correctas (ver los conteos OMML).

## Límites y diferencias con el PDF
- Los retoques manuales en Word se pierden al regenerar: hacerlos al final.
- Paginación distinta (Calibri ocupa más que Latin Modern).
- Los títulos se numeran "3.1" en vez de "3.1.". Los del anexo ("A", "A.1") son texto, no
  numeración automática de Word.
- Los índices de figuras y cuadros son listas fijas (conservan los títulos cortos): se
  regeneran con el script, no al editar a mano.
- Portada: no se reproducen logos ni minipages.
- Bibliografía: "and"/"In" como el PDF (cambiar en el .csl si se quiere "y"). Los títulos
  de revistas no van en cursiva.
