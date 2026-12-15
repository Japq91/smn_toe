#!/usr/bin/env python3
"""Compara el PDF original (LaTeX) con el PDF generado desde el .docx.

Uso: verificar.py <original.pdf> <desde_docx.pdf> <informe.docx> <pdftotext>

Cuenta titulos de seccion, figuras, cuadros y ecuaciones numeradas en ambos
PDF, revisa el .docx (OMML, campos SEQ/REF) y busca "??" o etiquetas
LaTeX sin resolver. Sale con codigo 1 si algo no cuadra.
"""
import re
import subprocess
import sys
import zipfile


def texto(pdf, pdftotext):
    return subprocess.run([pdftotext, "-layout", pdf, "-"], capture_output=True,
                          text=True, check=True).stdout


def paginas(pdf, pdftotext):
    info = subprocess.run([pdftotext.replace("pdftotext", "pdfinfo"), pdf],
                          capture_output=True, text=True).stdout
    m = re.search(r"Pages:\s+(\d+)", info)
    return int(m.group(1)) if m else -1


def cuerpo(t):
    """Texto a partir del primer titulo (sin portada ni indices)."""
    m = re.search(r"^\s*1\.?\s+Resumen\s*$", t, re.M)
    if m:
        return t[m.start():]
    # si no: las paginas que siguen a la ultima con un indice
    paginas = t.split("\f")
    ult = max((i for i, pg in enumerate(paginas)
               if re.search(r"^\s*(Índice|Contenido|Lista de (figuras|cuadros))", pg, re.M)), default=-1)
    return "\f".join(paginas[ult + 1:])


def titulos(t):
    # "3.1. Antecedentes" (LaTeX) o "3.1  Antecedentes" (Word)
    out = []
    for m in re.finditer(r"^\s{0,3}((?:\d+|[A-H])(?:\.\d+){0,2})\.?\s+([A-ZÁÉÍÓÚ][^\n]{2,90}?)\s*$", cuerpo(t), re.M):
        num, tit = m.group(1), re.sub(r"\s+", " ", m.group(2)).strip()
        if len(tit.split()) <= 12 and not re.search(r"[.,;:]$", tit):
            out.append((num, tit))
    # quedarse con la primera aparicion de cada numero en orden creciente
    vistos, res = set(), []
    for num, tit in out:
        if num not in vistos:
            vistos.add(num)
            res.append(f"{num} {tit}")
    return res


def leyendas(t, nombre):
    # "Figura 3:" o, en un anexo, "Figura A3:"
    ns = set(re.findall(r"^\s*%s ([A-Z]?\d+):" % nombre, cuerpo(t), re.M))
    return sorted(ns, key=lambda n: (re.sub(r"\d", "", n), int(re.sub(r"\D", "", n))))


def ecuaciones(t):
    return sorted({int(n) for n in re.findall(r"\((\d{1,3})\)\s*$", cuerpo(t), re.M)})


def main(orig, nuevo, docx, pdftotext):
    a, b = texto(orig, pdftotext), texto(nuevo, pdftotext)
    ok = True
    n_fig, n_cua, n_eq_orig = len(leyendas(a, "Figura")), len(leyendas(a, "Cuadro")), len(ecuaciones(a))

    def check(nombre, va, vb):
        nonlocal ok
        igual = va == vb
        ok &= igual
        print(f"[{'OK' if igual else 'DIFERENTE'}] {nombre}: original={va}  docx={vb}")

    print("== Paginas: original=%d  docx(LibreOffice)=%d" % (paginas(orig, pdftotext), paginas(nuevo, pdftotext)))
    ta, tb = titulos(a), titulos(b)
    norm = lambda xs: [re.sub(r"\s+", " ", x) for x in xs]
    check("titulos de seccion (n)", len(ta), len(tb))
    faltan = [x for x in norm(ta) if x not in norm(tb)]
    if faltan:
        ok = False
        print("   titulos del original que no aparecen igual en el docx:", faltan)
    check("figuras (leyendas 'Figura N:')", leyendas(a, "Figura"), leyendas(b, "Figura"))
    check("cuadros (leyendas 'Cuadro N:')", leyendas(a, "Cuadro"), leyendas(b, "Cuadro"))
    check("ecuaciones numeradas (N)", ecuaciones(a), ecuaciones(b))
    check("entradas en 'Referencias'",
          len(re.findall(r"\b(?:19|20)\d\d\.(?: doi:|\s*$)", a.split("Referencias")[-1], re.M)),
          len(re.findall(r"\b(?:19|20)\d\d\.(?: doi:|\s*$)", b.split("Referencias")[-1], re.M)))

    print("== Restos sin resolver en el PDF del docx")
    patrones = [r"\?\?", r"\b(?:fig|tab|sec|eq):[a-z_]", r"\\(?:ref|cite|label|textbf|emph)\b",
                r"ALP@", r"-WORD\b", r"Error! ", r"¡Error!"]
    for p in patrones:
        hits = re.findall(r".{0,30}%s.{0,30}" % p, b)
        if hits:
            ok = False
            print(f"   [MAL] {p}: {hits[:3]}")
    print("   (ninguno)" if ok else "")

    print("== Estructura del .docx")
    with zipfile.ZipFile(docx) as z:
        x = z.read("word/document.xml").decode()
    n_eq = len(re.findall(r'<w:pStyle w:val="Ecuacion"\s*/>(?:(?!</w:p>).)*<m:oMath>', x))
    print(f"   ecuaciones OMML numeradas: {n_eq}; objetos m:oMath totales: {x.count('<m:oMath>')}")
    print(f"   campos SEQ Figura: {x.count('SEQ Figura')}, SEQ Cuadro: {x.count('SEQ Cuadro')}, "
          f"REF: {len(re.findall(r'> REF Ref_', x))}, PAGEREF: {x.count('PAGEREF')}, TOC: {x.count(' TOC ')}")
    print(f"   imagenes incrustadas: {x.count('<pic:pic')}; tablas: {x.count('<w:tbl>')}")
    # mismas cantidades que en el PDF original (no hay numeros fijos)
    check("ecuaciones OMML numeradas en el .docx", n_eq_orig, n_eq)
    check("campos SEQ Figura en el .docx", n_fig, x.count("SEQ Figura"))
    check("campos SEQ Cuadro en el .docx", n_cua, x.count("SEQ Cuadro"))
    print("\nRESULTADO:", "TODO CUADRA" if ok else "HAY DIFERENCIAS (ver arriba)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main(*sys.argv[1:])
