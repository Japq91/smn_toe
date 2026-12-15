#!/usr/bin/env python3
"""Prepara una copia del informe LaTeX para que pandoc la lea bien.

Uso: prep.py <tex_principal> <salida.tex>

No toca los originales: lee el .tex principal y sus \\input y escribe en la
carpeta de <salida.tex>:
  - el .tex aplanado, con estos cambios:
      * portada, \\tableofcontents, \\listoffigures y \\listoftables ->
        marcadores que el filtro Lua (filtros/informe.lua) sustituye por OpenXML;
      * cada tikzpicture -> \\includegraphics{figs/tikz_N.png} (y tikz_N.tex,
        documento standalone que compila convertir.sh);
      * \\archivo{} -> \\texttt{} y \\citealp -> cita marcada (sin corchetes);
      * especificaciones de columna L{..}/\\dimexpr -> p{fraccion\\linewidth};
      * \\graphicspath -> figs/;
  - referencias.bib (acentos en UTF-8);
  - word.json: portada y encabezado leidos del .tex, alineacion de las
    columnas de cada cuadro y conteos de figuras/cuadros/ecuaciones (el
    filtro Lua avisa si pandoc pierde alguno).

Si falta algo imprescindible termina con "ERROR (prep.py): ..." y explica
que buscar en el .tex.
"""
import json
import re
import sys
from pathlib import Path

TABCOLSEP_CM = 6 / 72.27 * 2.54
TWIPS_CM = 567
VFILL = 3400                    # \vfill de la portada -> espacio fijo (twips)
TAMANOS = {"tiny": 10, "scriptsize": 14, "footnotesize": 16, "small": 20,
           "normalsize": None, "large": 24, "Large": 34, "LARGE": 40,
           "huge": 48, "Huge": 50}
# \large en LaTeX 11pt es 12pt, pero en la portada original se uso 14pt
TAMANOS["large"] = 28


class ErrorPrep(Exception):
    pass


def exigir(cond, mensaje):
    if not cond:
        raise ErrorPrep(mensaje)


def aviso(mensaje):
    print("   AVISO (prep.py): " + mensaje, file=sys.stderr)


def leer(ruta):
    ruta = Path(ruta)
    exigir(ruta.exists(), "no existe el archivo %s" % ruta)
    return ruta.read_text(encoding="utf-8")


def sin_comentarios(texto):
    # % de comentario (no \%), conservando el salto de linea
    return re.sub(r"(?<!\\)%[^\n]*", "", texto)


def aplanar(texto, base):
    def sub(m):
        nombre = m.group(1)
        ruta = (base / nombre)
        if not ruta.exists() and ruta.suffix != ".tex":
            ruta = ruta.with_name(ruta.name + ".tex")
        exigir(ruta.exists(), "\\input{%s}: no existe %s" % (nombre, ruta))
        return aplanar(sin_comentarios(leer(ruta)), base)
    return re.sub(r"\\(?:input|include)\{([^}]+)\}", sub, texto)


def llaves(s, i):
    """Devuelve (contenido, indice_fin) del grupo {..} que empieza en s[i]."""
    assert s[i] == "{"
    nivel = 0
    for k in range(i, len(s)):
        if s[k] == "{":
            nivel += 1
        elif s[k] == "}":
            nivel -= 1
            if nivel == 0:
                return s[i + 1:k], k + 1
    raise ErrorPrep("llaves sin cerrar cerca de: %r" % s[i:i + 60])


def a_twips(valor):
    m = re.match(r"\s*([-0-9.]+)\s*(cm|mm|pt|em|in)", valor)
    if not m:
        return 0
    n = float(m.group(1))
    cm = {"cm": n, "mm": n / 10, "pt": n / 72.27 * 2.54, "em": n * 0.39, "in": n * 2.54}[m.group(2)]
    return int(round(cm * TWIPS_CM))


# ------------------------------------------------------------------
# texto LaTeX -> texto plano (portada y encabezado)
# ------------------------------------------------------------------
def macros_simples(tex):
    r"""\newcommand{\x}{valor} sin argumentos -> {"x": valor}."""
    out = {}
    for m in re.finditer(r"\\(?:re)?newcommand\*?\{?\\(\w+)\}?\{", tex):
        valor, _ = llaves(tex, m.end() - 1)
        out[m.group(1)] = valor
    return out


def plano(s, macros):
    for _ in range(3):              # macros que usan otras macros
        s = re.sub(r"\\(\w+)(?![\w{])\s?", lambda m: macros.get(m.group(1), m.group(0)), s)
    s = re.sub(r"N\.\s*\\textsuperscript\{o\}", "N.º", s)
    s = re.sub(r"\\textsuperscript\{o\}", "º", s)
    s = re.sub(r"\\textsuperscript\{a\}", "ª", s)
    s = s.replace("---", "—").replace("--", "–").replace("~", " ").replace(r"\,", " ")
    s = re.sub(r"\\\\(\[[^\]]*\])?", "\n", s)
    s = s.replace(r"\&", "&").replace(r"\%", "%").replace(r"\_", "_")
    s = re.sub(r"\\(?:par|centering|noindent|bfseries|itshape|mdseries|normalfont|"
               r"tiny|scriptsize|footnotesize|small|normalsize|large|Large|LARGE|huge|Huge)\b", "", s)
    s = re.sub(r"\\\w+\*?", "", s)    # \textbf, \emph, ... quedan solo con su texto
    s = s.replace("{", "").replace("}", "")
    lineas = [re.sub(r"\s+", " ", l).strip() for l in s.split("\n")]
    return "\n".join(l for l in lineas if l)


def portada(bloque, macros):
    r"""Interpreta el titlepage: \rule, \vspace, \vfill y grupos {\tamano \bfseries texto \par}."""
    items, antes, i = [], 0, 0
    while i < len(bloque):
        resto = bloque[i:]
        m = re.match(r"\\rule(\[[^\]]*\])?\{", resto)
        if m:
            ancho, k = llaves(bloque, i + m.end() - 1)
            _, k = llaves(bloque, k)
            f = re.match(r"\s*([0-9.]*)\s*\\(?:text|line)width", ancho)
            items.append({"tipo": "filete", "ancho": float(f.group(1) or 1) if f else 1.0, "antes": antes})
            antes, i = 0, k
            continue
        m = re.match(r"\\vspace\*?\{", resto)
        if m:
            valor, k = llaves(bloque, i + m.end() - 1)
            antes, i = antes + a_twips(valor), k
            continue
        if resto.startswith(r"\vfill"):
            antes, i = antes + VFILL, i + len(r"\vfill")
            continue
        if resto.startswith("{"):
            grupo, k = llaves(bloque, i)
            tam = None
            for nombre, valor in TAMANOS.items():
                if re.search(r"\\%s\b" % nombre, grupo):
                    tam = valor
            negrita = bool(re.search(r"\\bfseries\b|\\textbf\{", grupo))
            texto = plano(grupo, macros)
            if texto:
                items.append({"tipo": "texto", "texto": texto, "negrita": negrita,
                              "tam": tam, "antes": antes})
                antes = 0
            i = k
            continue
        m = re.match(r"\\[A-Za-z]+\*?", resto)
        if m:
            i += m.end()
            continue
        if not resto[0].isspace():
            # texto suelto fuera de un grupo: hasta el siguiente \par o linea en blanco
            m = re.match(r"(.+?)(\\par\b|\n\s*\n|$)", resto, re.S)
            texto = plano(m.group(1), macros)
            if texto:
                items.append({"tipo": "texto", "texto": texto, "negrita": False,
                              "tam": None, "antes": antes})
                antes = 0
            i += max(m.end(), 1)
            continue
        i += 1
    return items


# ------------------------------------------------------------------
# cuadros
# ------------------------------------------------------------------
def columnas(spec, ancho_cm):
    r"""Traduce una especificacion con L{..}/p{..}/\dimexpr a p{fraccion\linewidth}.

    Devuelve (spec_nueva, alineaciones). Las fracciones incluyen el
    \tabcolsep de cada lado, asi que un cuadro de ancho completo suma 1.
    """
    spec = spec.replace("@{}", "")
    cols, i = [], 0
    while i < len(spec):
        c = spec[i]
        if c in "LpmbCR" and i + 1 < len(spec) and spec[i + 1] == "{":
            arg, i = llaves(spec, i + 1)
            cols.append(({"C": "c", "R": "r"}.get(c, "l"), arg))
        elif c in "lcr":
            cols.append((c, None))
            i += 1
        elif c in "<>!@" and i + 1 < len(spec) and spec[i + 1] == "{":
            _, i = llaves(spec, i + 1)      # >{\raggedright...}: se ignora
        elif c.isalpha():
            # tipo de columna propio (\newcolumntype) o de un paquete (X, S, ...):
            # pandoc no lo entiende y perderia el cuadro; se toma como "l"
            aviso("columna '%s' desconocida en {%s}: se convierte en columna de texto" % (c, spec))
            cols.append(("l", None))
            i += 1
        else:
            i += 1
    exigir(cols, "especificacion de columnas vacia o no reconocida: {%s}" % spec)
    fijos = [float(a[:-2]) for _, a in cols if a and re.fullmatch(r"[0-9.]+cm", a.strip())]
    sin_ancho = [t for t, a in cols if a is None]
    # columnas l/c/r sin ancho: el \dimexpr de la ultima columna dice cuanto
    # se les reservo (\textwidth - <cm de las fijas> - <cm implicitos> - n\tabcolsep)
    dimexpr = next((a for _, a in cols if a and "dimexpr" in a), None)
    implicito = 1.5 * len(sin_ancho)
    if dimexpr:
        restados = sum(float(x) for x in re.findall(r"-\s*([0-9.]+)\s*cm", dimexpr))
        if sin_ancho:
            implicito = max(restados - sum(fijos), 0.8 * len(sin_ancho))
    out, alin = [], []
    for t, a in cols:
        if a is None:
            w = implicito / len(sin_ancho)
        elif re.fullmatch(r"\s*[0-9.]+cm\s*", a):
            w = float(a.strip()[:-2])
        elif "dimexpr" in a:
            restados = sum(float(x) for x in re.findall(r"-\s*([0-9.]+)\s*cm", a))
            n_sep = sum(float(x) for x in re.findall(r"-\s*([0-9.]*)\\tabcolsep", a.replace("-\\tabcolsep", "-1\\tabcolsep")))
            w = ancho_cm - restados - n_sep * TABCOLSEP_CM
        elif re.fullmatch(r"\s*[0-9.]*\\(?:text|line)width\s*", a):
            w = float(re.match(r"\s*([0-9.]*)", a).group(1) or 1) * ancho_cm
        else:
            w = a_twips(a) / TWIPS_CM or 2.0
        frac = (w + 2 * TABCOLSEP_CM) / (ancho_cm + 2 * TABCOLSEP_CM)
        out.append(r"p{%.3f\linewidth}" % frac)
        alin.append(t)
    return "".join(out), alin


def tablas(texto, ancho_cm):
    alineaciones = {}
    for env in ("longtable", "tabular", "tabularx"):
        pat = r"\begin{%s}" % env
        pos = 0
        while True:
            i = texto.find(pat, pos)
            if i < 0:
                break
            j = i + len(pat)
            if env == "tabularx":            # \begin{tabularx}{ancho}{spec}
                _, j = llaves(texto, j)
            spec, k = llaves(texto, j)
            nueva, alin = columnas(spec, ancho_cm)
            if env == "tabularx":
                pat_n = r"\begin{tabular}"
                fin = texto.find(r"\end{tabularx}", k)
                texto = texto[:fin] + r"\end{tabular}" + texto[fin + len(r"\end{tabularx}"):]
            else:
                pat_n = pat
            # etiqueta del cuadro: dentro del longtable o del table que lo envuelve
            ini = i if env == "longtable" else max(texto.rfind(r"\begin{table}", 0, i), 0)
            fin = texto.find(r"\end{%s}" % ("longtable" if env == "longtable" else "table"), i)
            m = re.search(r"\\label\{(tab:[^}]*)\}", texto[ini:fin if fin > 0 else None])
            if m:
                alineaciones[m.group(1)] = alin
            nuevo = pat_n + "{" + nueva + "}"
            texto = texto[:i] + nuevo + texto[k:]
            pos = i + len(nuevo)
    return texto, alineaciones


ACENTOS = {"'": "\u0301", "`": "\u0300", "^": "\u0302", '"': "\u0308", "~": "\u0303",
           "c": "\u0327"}


def bib_utf8(texto):
    """{\\'A}, \\'{a}, {\\'a}, {\\c c} -> caracteres precompuestos."""
    import unicodedata

    def sub(m):
        return unicodedata.normalize("NFC", m.group(2) + ACENTOS[m.group(1)])
    texto = re.sub(r"\{\\(['`^\"~])\{([A-Za-z])\}\}", sub, texto)
    texto = re.sub(r"\{\\(['`^\"~])([A-Za-z])\}", sub, texto)
    texto = re.sub(r"\\(['`^\"~])\{([A-Za-z])\}", sub, texto)
    texto = re.sub(r"\\(['`^\"~])([A-Za-z])", sub, texto)
    texto = re.sub(r"\{\\(c) ([A-Za-z])\}|\\(c)\{([A-Za-z])\}",
                   lambda m: unicodedata.normalize("NFC", (m.group(2) or m.group(4)) + "\u0327"), texto)
    return texto.replace(r"{\i}", "i").replace(r"\i ", "i")


TIKZ_STANDALONE = r"""\documentclass[11pt,border=4pt]{standalone}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage[spanish,es-noshorthands]{babel}
\usepackage{xcolor}
\usepackage{tikz}
%s
\begin{document}
%s
\end{document}
"""


def main(tex_principal, salida):
    tex_principal = Path(tex_principal).resolve()
    dir_informe = tex_principal.parent
    salida = Path(salida)
    tex = aplanar(sin_comentarios(leer(tex_principal)), dir_informe)
    exigir(r"\begin{document}" in tex, "%s no tiene \\begin{document}" % tex_principal.name)
    macros = macros_simples(tex)
    preambulo = tex.split(r"\begin{document}", 1)[0]

    m = re.search(r"\\geometry\{[^}]*\bmargin=([0-9.]+)cm", tex) or \
        re.search(r"\\usepackage\[[^\]]*\bmargin=([0-9.]+)cm", tex)
    ancho_cm = 21.0 - 2 * (float(m.group(1)) if m else 2.5)

    # Macros propias: \archivo{} usa \hypersetup y \url, que pandoc no
    # necesita; se deja como monoespaciada.
    tex = re.sub(r"\\newcommand\{\\archivo\}\[1\]\{.*\}\n", "", tex)
    tex = re.sub(r"\\archivo\{([^}]*)\}",
                 lambda m: r"\texttt{%s}" % m.group(1).replace("_", r"\_"), tex)
    tex = re.sub(r"\\newcolumntype\{.\}.*\n", "", tex)
    tex = re.sub(r"\\graphicspath\{.*\}\n", r"\\graphicspath{{./}}\n", tex)
    tex = tex.replace("figuras/", "figs/")
    # figuras en PDF: convertir.sh las pasa a PNG
    tex = re.sub(r"(\\includegraphics(?:\[[^\]]*\])?\{figs/[^}]*?)\.pdf\}", r"\1.png}", tex)

    datos = {"portada": [], "encabezado": "", "alineaciones": {}, "conteos": {}}

    # Encabezado: el texto del \fancyhead que no es el numero de pagina
    for m in re.finditer(r"\\fancyhead(?:\[[^\]]*\])?\{", tex):
        contenido, _ = llaves(tex, m.end() - 1)
        if r"\thepage" not in contenido and plano(contenido, macros):
            datos["encabezado"] = plano(contenido, macros).replace("\n", " ")
            break
    if not datos["encabezado"]:
        aviso("no hay \\fancyhead con texto: el Word saldra sin texto en el encabezado")

    # Portada e indices -> marcadores (el filtro Lua los reemplaza)
    m = re.search(r"\\begin\{titlepage\}(.*?)\\end\{titlepage\}", tex, re.S)
    if m:
        datos["portada"] = portada(m.group(1), macros)
        tex = tex[:m.start()] + "\n\nPORTADA-WORD\n\n" + tex[m.end():]
    else:
        aviso("no hay \\begin{titlepage}: el Word saldra sin portada")
    for comando, marca in ((r"\tableofcontents", "INDICE-WORD"),
                           (r"\listoffigures", "INDICE-FIGURAS-WORD"),
                           (r"\listoftables", "INDICE-CUADROS-WORD")):
        tex = tex.replace(comando, "\n\n%s\n\n" % marca)

    # \clearpage de la parte preliminar: los saltos los pone el filtro;
    # los del cuerpo se conservan como SALTO-WORD.
    if r"\pagenumbering{arabic}" in tex:
        pre, cuerpo = tex.split(r"\pagenumbering{arabic}", 1)
    else:
        aviso("no hay \\pagenumbering{arabic}: se toma como parte preliminar lo que "
              "precede al primer \\section")
        k = tex.find(r"\section", tex.index(r"\begin{document}"))
        exigir(k >= 0, "el documento no tiene ningun \\section")
        pre, cuerpo = tex[:k], tex[k:]
    pre = re.sub(r"\\pagenumbering\{\w+\}", "", pre)
    pre = re.sub(r"\\(?:clearpage|newpage|cleardoublepage)\b", "", pre)
    tex = pre + re.sub(r"\\(?:clearpage|newpage|cleardoublepage)\b", "\n\nSALTO-WORD\n\n", cuerpo)

    # Subfiguras: el ancho del subfigure pasa a la imagen
    tex = re.sub(r"\\begin\{subfigure\}(\[\w\])?\{([0-9.]*)\\(?:text|line)width\}(\s*)\\includegraphics\[width=\\(?:text|line)width\]",
                 lambda m: r"\begin{subfigure}%s{%s\textwidth}%s\includegraphics[width=%s\textwidth]"
                 % (m.group(1) or "", m.group(2), m.group(3), m.group(2) or "1"), tex)

    # TikZ -> PNG: cada tikzpicture se guarda como documento standalone
    # (src/tikz_N.tex) y convertir.sh lo compila a figs/tikz_N.png (200 dpi).
    # La imagen va sin ancho: pandoc usa los 200 dpi del PNG (tamano real).
    libs = "\n".join(re.findall(r"\\(?:usetikzlibrary|tikzset|definecolor|colorlet)\b.*", preambulo))
    n_tikz = 0
    while True:
        m = re.search(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", tex, re.S)
        if not m:
            break
        n_tikz += 1
        salida.with_name("tikz_%d.tex" % n_tikz).write_text(
            TIKZ_STANDALONE % (libs, m.group(0)), encoding="utf-8")
        tex = tex[:m.start()] + r"\includegraphics{figs/tikz_%d.png}" % n_tikz + tex[m.end():]

    # enumitem [label=(\roman*)] -> sintaxis del paquete enumerate, que pandoc entiende
    contadores = {r"\roman*": "i", r"\Roman*": "I", r"\alph*": "a", r"\Alph*": "A", r"\arabic*": "1"}

    def etiqueta(m):
        lab = m.group(1)
        for c, v in contadores.items():
            if c in lab:
                return r"\begin{enumerate}[%s]" % lab.replace(c, v)
        return r"\begin{enumerate}"
    tex = re.sub(r"\\begin\{enumerate\}\[[^\]]*?label=\{?([^,\]}]*)\}?[^\]]*\]", etiqueta, tex)

    # \citealp: cita sin corchetes. Se marca con un prefijo que el filtro
    # Lua retira despues de citeproc.
    tex = re.sub(r"\\citealp\{([^}]*)\}", r"\\citep[ALP@][]{\1}", tex)

    # \small, \begingroup/\endgroup alrededor de tablas: pandoc los ignora,
    # pero \begingroup\small dentro de un parrafo lo ensucia.
    tex = tex.replace(r"\begingroup\small", "").replace(r"\endgroup", "")

    # longtable: pandoc lee \endfirsthead y \endhead como dos filas de
    # encabezado; Word repite la primera en cada pagina (tblHeader).
    tex = re.sub(r"\\endfirsthead.*?\\endhead", r"\\endhead", tex, flags=re.S)

    # \citet{a,b,c} con autores distintos -> "\citet{a}, \citet{b}, ..."
    # (natbib: "John et al. [2023], Deng et al. [2022], ..."); las claves
    # consecutivas del mismo autor quedan juntas ("Ryu et al. [2024, 2025]").
    def citet(m):
        claves = [k.strip() for k in m.group(1).split(",")]
        grupos = []
        for k in claves:
            raiz = (re.match(r"[A-Za-z]+", k) or re.match(r".*", k)).group(0).lower()
            if grupos and grupos[-1][0] == raiz:
                grupos[-1][1].append(k)
            else:
                grupos.append((raiz, [k]))
        return ", ".join(r"\citet{%s}" % ",".join(g) for _, g in grupos)
    tex = re.sub(r"\\citet\{([^}]*,[^}]*)\}", citet, tex)

    # Recuadros \newtcolorbox{nombre}{... title={Titulo}}: el contenido se
    # marca con CAJA-INICIO-WORD / CAJA-FIN-WORD; informe.lua lo pone en el
    # estilo "Recuadro" (borde y fondo) con el titulo en "RecuadroTitulo".
    datos["cajas"] = {}
    for m in re.finditer(r"\\newtcolorbox\{(\w+)\}", tex):
        defin = tex[m.end():m.end() + 2000]
        t = re.search(r"title=\{([^}]*)\}", defin.split("\n\n")[0])
        datos["cajas"][m.group(1)] = plano(t.group(1), macros) if t else ""
    for nombre in datos["cajas"]:
        tex = re.sub(r"\\begin\{%s\}(\[[^\]]*\])?" % nombre,
                     "\n\nCAJA-INICIO-WORD-%s\n\n" % nombre, tex)
        tex = tex.replace(r"\end{%s}" % nombre, "\n\nCAJA-FIN-WORD\n\n")
    if datos["cajas"]:
        tex = re.sub(r"\\newtcolorbox\{\w+\}\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}\n?", "", tex)

    # Anexo: \appendix (+ \renewcommand{\thefigure}{A\arabic{figure}} y
    # \setcounter{...}{0}) -> marcador ANEXO-WORD; informe.lua numera las
    # secciones como A, A.1, ... y figuras/cuadros con el prefijo del .tex.
    datos["anexo"] = {"figura": "", "cuadro": "", "reinicia_figura": False, "reinicia_cuadro": False}
    m = re.search(r"\\appendix\b", tex)
    if m:
        resto = tex[m.end():]
        for clave, cont in (("figura", "figure"), ("cuadro", "table")):
            r = re.search(r"\\renewcommand\{?\\the%s\}?\{(.*?)\\arabic\{%s\}\}" % (cont, cont), resto)
            if r:
                datos["anexo"][clave] = plano(r.group(1), macros)
            datos["anexo"]["reinicia_" + clave] = bool(
                re.search(r"\\setcounter\{%s\}\{0\}" % cont, resto))
        resto = re.sub(r"\\renewcommand\{?\\the(?:figure|table)\}?\{.*?\\arabic\{(?:figure|table)\}\}\s*", "", resto)
        resto = re.sub(r"\\setcounter\{(?:figure|table)\}\{0\}\s*", "", resto)
        tex = tex[:m.start()] + "\n\nANEXO-WORD\n\n" + resto

    tex, datos["alineaciones"] = tablas(tex, ancho_cm)

    # "pCO$_2$": subindice sin base -> \textsubscript (OMML no admite base vacia)
    tex = re.sub(r"\$_\{?(\w+)\}?\$", r"\\textsubscript{\1}", tex)

    # Bibliografia: pandoc --citeproc la inserta en el div #refs
    m = re.search(r"\\bibliography\{([^}]*)\}", tex)
    if m:
        nombre = m.group(1).split(",")[0].strip()
        ruta_bib = dir_informe / (nombre if nombre.endswith(".bib") else nombre + ".bib")
        salida.with_name("referencias.bib").write_text(bib_utf8(leer(ruta_bib)), encoding="utf-8")
        tex = re.sub(r"(\\bibliographystyle\{[^}]*\}\s*)?\\bibliography\{[^}]*\}",
                     "\n\\\\section*{Referencias}\n\\\\label{sec:referencias_bib}\n\n"
                     "REFERENCIAS-WORD\n", tex)
    else:
        aviso("no hay \\bibliography{...}: el Word saldra sin lista de referencias")
        salida.with_name("referencias.bib").write_text("", encoding="utf-8")

    cuerpo = tex.split(r"\begin{document}", 1)[1]
    datos["conteos"] = {
        "figuras": len(re.findall(r"\\begin\{figure\*?\}", cuerpo)),
        "cuadros": len(re.findall(r"\\label\{tab:", cuerpo)),
        "cuadros_sin_tab": len(re.findall(r"\\begin\{(?:table\*?|longtable)\}", cuerpo)),
        "ecuaciones": len(re.findall(r"\\begin\{equation\}", cuerpo)),
        "tikz": n_tikz,
    }
    if datos["conteos"]["cuadros"] != datos["conteos"]["cuadros_sin_tab"]:
        aviso("hay %d cuadros pero solo %d con \\label{tab:...}; los que no tengan una etiqueta "
              "tab:... no se numeran en el Word" % (datos["conteos"]["cuadros_sin_tab"],
                                                     datos["conteos"]["cuadros"]))

    salida.write_text(tex, encoding="utf-8")
    salida.with_name("word.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1),
                                             encoding="utf-8")
    salida.with_suffix(".yaml").write_text(
        "---\nlang: es-PE\ndatos_word: \"%s\"\n---\n" % salida.with_name("word.json"), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        main(*sys.argv[1:])
    except ErrorPrep as e:
        sys.exit("ERROR (prep.py): %s" % e)
