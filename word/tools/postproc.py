#!/usr/bin/env python3
"""Ultimos retoques al .docx que pandoc no expone como opcion.

Uso: postproc.py <entrada.docx> <salida.docx> <src/word.json>

El texto del encabezado es el del \\fancyhead del .tex (lo extrae prep.py).

  - Encabezado como el del PDF (titulo corto a la izquierda, pagina a la
    derecha, filete inferior), sin encabezado en la portada.
  - Tres secciones: portada (sin encabezado), indices en romanos (i, ii) y
    cuerpo en arabigos desde 1, completando los sectPr que deja el filtro Lua.
  - Ecuaciones: acento de \bar valido para Word y corridas de letras unidas.
  - <w:updateFields>: Word ofrece actualizar indice, PAGEREF y REF al abrir.
"""
import json
import re
import sys
import zipfile

NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
HDR_TYPE = NS_R + "/header"
CT_HDR = "application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"
W_NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="%s"' % NS_R)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def cabecera(texto):
    pagina = ('<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
              '<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
              '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r>'
              '<w:r><w:fldChar w:fldCharType="end"/></w:r>')
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<w:hdr {W_NS}><w:p><w:pPr><w:pStyle w:val="Encabezado"/></w:pPr>'
            f'<w:r><w:t xml:space="preserve">{esc(texto)}</w:t></w:r><w:r><w:tab/></w:r>'
            f'{pagina}</w:p></w:hdr>')


VACIA = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
         f'<w:hdr {W_NS}><w:p><w:pPr><w:spacing w:after="0"/></w:pPr></w:p></w:hdr>')


def main(entrada, salida, ruta_datos):
    texto = json.loads(open(ruta_datos, encoding="utf-8").read()).get("encabezado", "")
    zin = zipfile.ZipFile(entrada)
    archivos = {i.filename: zin.read(i.filename) for i in zin.infolist()}

    rels = archivos["word/_rels/document.xml.rels"].decode()
    rels = rels.replace("</Relationships>",
                        f'<Relationship Id="rIdHdrE1" Type="{HDR_TYPE}" Target="header_e1.xml"/>'
                        f'<Relationship Id="rIdHdrVacia" Type="{HDR_TYPE}" Target="header_vacia.xml"/>'
                        "</Relationships>")
    archivos["word/_rels/document.xml.rels"] = rels.encode()
    archivos["word/header_e1.xml"] = cabecera(texto).encode()
    archivos["word/header_vacia.xml"] = VACIA.encode()
    ct = archivos["[Content_Types].xml"].decode()
    ct = ct.replace("</Types>",
                    f'<Override PartName="/word/header_e1.xml" ContentType="{CT_HDR}"/>'
                    f'<Override PartName="/word/header_vacia.xml" ContentType="{CT_HDR}"/></Types>')
    archivos["[Content_Types].xml"] = ct.encode()

    doc = archivos["word/document.xml"].decode()
    # sectPr final (el del cuerpo): desde el ultimo <w:sectPr> hasta </w:body>
    final = doc[doc.rindex("<w:sectPr>"):doc.index("</w:body>") + len("</w:body>")]
    pg = re.search(r"<w:pgSz[^>]*/>\s*<w:pgMar[^>]*/>", final).group(0)
    hdr = '<w:headerReference w:type="default" r:id="rIdHdrE1"/>'
    vacia = '<w:headerReference w:type="default" r:id="rIdHdrVacia"/>'
    reemplazos = [
        # portada: sin encabezado ni numero
        ('<w:sectPr><w:titlePg/></w:sectPr>',
         '<w:sectPr>' + vacia + pg + '<w:cols w:space="708"/></w:sectPr>'),
        # indices: i, ii, ...
        ('<w:sectPr><w:pgNumType w:fmt="lowerRoman" w:start="1"/></w:sectPr>',
         '<w:sectPr>' + hdr + pg + '<w:pgNumType w:fmt="lowerRoman" w:start="1"/>'
         '<w:cols w:space="708"/></w:sectPr>'),
    ]
    # (sin portada o sin indices en el .tex, falta el salto correspondiente)
    for viejo, nuevo in reemplazos:
        doc = doc.replace(viejo, nuevo)
    cuerpo = ('<w:sectPr>' + hdr + pg + '<w:pgNumType w:fmt="decimal" w:start="1"/>'
              '<w:cols w:space="708"/></w:sectPr></w:body>')
    doc = doc.replace(final, cuerpo)
    # \bar{}: texmath usa U+203E; Word y LibreOffice esperan U+0305
    doc = doc.replace('<m:chr m:val="\u203e" />', '<m:chr m:val="\u0305" />')
    # texmath parte \mathrm{var}, TOE, min... en una corrida por letra:
    # se unen las letras rectas consecutivas en una sola corrida.
    letra = r'<m:r><m:rPr><m:sty m:val="p" /></m:rPr><m:t>([A-Za-z]+)</m:t></m:r>'
    patron = re.compile("(?:%s){2,}" % letra)
    doc = patron.sub(lambda m: '<m:r><m:rPr><m:sty m:val="p" /></m:rPr><m:t>%s</m:t></m:r>'
                     % "".join(re.findall(r"<m:t>([A-Za-z]+)</m:t>", m.group(0))), doc)
    archivos["word/document.xml"] = doc.encode()

    st = archivos["word/settings.xml"].decode()
    if "updateFields" not in st:
        st = re.sub(r"(<w:settings[^>]*>)", r'\1<w:updateFields w:val="true"/>', st, count=1)
    archivos["word/settings.xml"] = st.encode()

    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        for nombre in zin.namelist():
            z.writestr(nombre, archivos[nombre])
        for nombre in ("word/header_e1.xml", "word/header_vacia.xml"):
            z.writestr(nombre, archivos[nombre])


if __name__ == "__main__":
    main(*sys.argv[1:])
