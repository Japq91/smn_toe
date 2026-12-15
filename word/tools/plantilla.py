#!/usr/bin/env python3
"""Crea la plantilla de estilos (reference.docx) a partir de la de pandoc.

Uso: plantilla.py <reference_pandoc.docx> <salida.docx>

Calibri 11 pt, A4, margenes de 2,5 cm, titulos en negro, tablas con
filetes tipo booktabs, leyendas en 10 pt y estilos para el indice,
las ecuaciones numeradas y la bibliografia con sangria francesa.
"""
import re
import sys
import zipfile

CM = 567                      # twips por cm
ANCHO = 11906 - 2 * 1417      # ancho util A4 con margenes de 2,5 cm (twips)
FUENTE = '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Calibri" w:cs="Calibri"/>'


def estilo(tipo, sid, nombre, ppr="", rpr="", base="Normal", extra=""):
    return (f'<w:style w:type="{tipo}" w:customStyle="1" w:styleId="{sid}">'
            f'<w:name w:val="{nombre}"/><w:basedOn w:val="{base}"/>{extra}'
            f'<w:qFormat/><w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>')


def titulo(n, tam, antes, despues):
    return (f'<w:style w:type="paragraph" w:styleId="Heading{n}">'
            f'<w:name w:val="heading {n}"/><w:basedOn w:val="Normal"/>'
            f'<w:next w:val="BodyText"/><w:uiPriority w:val="9"/><w:qFormat/>'
            f'<w:pPr><w:keepNext/><w:keepLines/>'
            f'<w:spacing w:before="{antes}" w:after="{despues}"/>'
            f'<w:tabs><w:tab w:val="left" w:pos="{[0, 567, 680, 850][n]}"/></w:tabs>'
            f'<w:jc w:val="left"/><w:outlineLvl w:val="{n - 1}"/></w:pPr>'
            f'<w:rPr>{FUENTE}<w:b/><w:bCs/><w:color w:val="000000"/>'
            f'<w:sz w:val="{tam}"/><w:szCs w:val="{tam}"/></w:rPr></w:style>')


def toc(n, sangria):
    return (f'<w:style w:type="paragraph" w:styleId="TOC{n}">'
            f'<w:name w:val="toc {n}"/><w:basedOn w:val="Normal"/>'
            f'<w:next w:val="Normal"/><w:uiPriority w:val="39"/><w:unhideWhenUsed/>'
            f'<w:pPr><w:tabs><w:tab w:val="right" w:leader="{"none" if n == 1 else "dot"}" w:pos="{ANCHO}"/></w:tabs>'
            f'<w:spacing w:before="{120 if n == 1 else 0}" w:after="40"/>'
            f'<w:ind w:left="{sangria}"/></w:pPr>'
            f'<w:rPr>{"<w:b/><w:bCs/>" if n == 1 else ""}</w:rPr></w:style>')


NUEVOS = {
    "BodyText": estilo("paragraph", "BodyText", "Body Text",
                       '<w:spacing w:before="0" w:after="120" w:line="264" w:lineRule="auto"/><w:jc w:val="both"/>',
                       extra='<w:link w:val="BodyTextChar"/>'),
    "FirstParagraph": estilo("paragraph", "FirstParagraph", "First Paragraph",
                             base="BodyText", extra='<w:next w:val="BodyText"/>'),
    "Compact": estilo("paragraph", "Compact", "Compact",
                      '<w:spacing w:before="20" w:after="20"/><w:jc w:val="left"/>',
                      '<w:sz w:val="20"/><w:szCs w:val="20"/>', base="BodyText"),
    "Heading1": titulo(1, 28, 360, 120),
    "Heading2": titulo(2, 24, 240, 100),
    "Heading3": titulo(3, 22, 200, 80),
    "Caption": estilo("paragraph", "Caption", "caption",
                      '<w:spacing w:before="80" w:after="200"/><w:jc w:val="both"/>',
                      '<w:sz w:val="20"/><w:szCs w:val="20"/>', base="BodyText"),
    "TableCaption": estilo("paragraph", "TableCaption", "Table Caption",
                           '<w:keepNext/><w:spacing w:before="200" w:after="80"/><w:jc w:val="center"/>',
                           base="Caption"),
    "ImageCaption": estilo("paragraph", "ImageCaption", "Image Caption",
                           '<w:spacing w:before="60" w:after="240"/>', base="Caption"),
    "Figure": estilo("paragraph", "Figure", "Figure",
                     '<w:keepNext/><w:spacing w:before="120" w:after="0"/><w:jc w:val="center"/>'),
    "CaptionedFigure": estilo("paragraph", "CaptionedFigure", "Captioned Figure",
                              '<w:keepNext/><w:spacing w:before="120" w:after="0"/><w:jc w:val="center"/>',
                              base="Figure"),
    "SubfigCaption": estilo("paragraph", "SubfigCaption", "Subfigure Caption",
                            '<w:keepNext/><w:spacing w:before="0" w:after="120"/><w:jc w:val="center"/>',
                            '<w:sz w:val="20"/><w:szCs w:val="20"/>'),
    "Ecuacion": estilo("paragraph", "Ecuacion", "Ecuacion numerada",
                       f'<w:tabs><w:tab w:val="center" w:pos="{ANCHO // 2}"/><w:tab w:val="right" w:pos="{ANCHO}"/></w:tabs>'
                       '<w:spacing w:before="120" w:after="120"/><w:jc w:val="left"/>'),
    "Bibliography": estilo("paragraph", "Bibliography", "Bibliography",
                           f'<w:spacing w:before="0" w:after="100"/><w:ind w:left="{int(0.6 * CM)}" w:hanging="{int(0.6 * CM)}"/><w:jc w:val="left"/>',
                           base="BodyText"),
    "TOCHeading": estilo("paragraph", "TOCHeading", "TOC Heading",
                         '<w:keepNext/><w:spacing w:before="240" w:after="200"/><w:outlineLvl w:val="9"/>',
                         f'{FUENTE}<w:b/><w:bCs/><w:sz w:val="28"/><w:szCs w:val="28"/>'),
    "TOC1": toc(1, 0),
    "TOC2": toc(2, int(0.5 * CM)),
    "TOC3": toc(3, int(1.0 * CM)),
    "TablaFigs": estilo("paragraph", "TablaFigs", "table of figures",
                        f'<w:tabs><w:tab w:val="left" w:pos="{int(1.2 * CM)}"/><w:tab w:val="right" w:leader="dot" w:pos="{ANCHO}"/></w:tabs>'
                        f'<w:spacing w:before="0" w:after="60"/><w:ind w:left="{int(1.2 * CM)}" w:hanging="{int(1.2 * CM)}"/>'),
    # Recuadros (tcolorbox): parrafos con el mismo borde y fondo forman una sola caja
    "Recuadro": estilo("paragraph", "Recuadro", "Recuadro",
                       '<w:pBdr><w:top w:val="single" w:sz="4" w:space="4" w:color="3A3A85"/>'
                       '<w:left w:val="single" w:sz="4" w:space="4" w:color="3A3A85"/>'
                       '<w:bottom w:val="single" w:sz="4" w:space="4" w:color="3A3A85"/>'
                       '<w:right w:val="single" w:sz="4" w:space="4" w:color="3A3A85"/></w:pBdr>'
                       '<w:shd w:val="clear" w:color="auto" w:fill="F7F7FC"/>'
                       '<w:spacing w:before="0" w:after="80"/><w:ind w:left="113" w:right="113"/>',
                       base="BodyText"),
    "RecuadroTitulo": estilo("paragraph", "RecuadroTitulo", "Recuadro titulo",
                             '<w:keepNext/><w:pBdr><w:top w:val="single" w:sz="4" w:space="4" w:color="3A3A85"/>'
                             '<w:left w:val="single" w:sz="4" w:space="4" w:color="3A3A85"/>'
                             '<w:bottom w:val="single" w:sz="4" w:space="4" w:color="3A3A85"/>'
                             '<w:right w:val="single" w:sz="4" w:space="4" w:color="3A3A85"/></w:pBdr>'
                             '<w:shd w:val="clear" w:color="auto" w:fill="3A3A85"/>'
                             '<w:spacing w:before="160" w:after="0"/><w:ind w:left="113" w:right="113"/><w:jc w:val="left"/>',
                             '<w:b/><w:bCs/><w:color w:val="FFFFFF"/><w:sz w:val="20"/><w:szCs w:val="20"/>',
                             base="BodyText"),
    "Encabezado": estilo("paragraph", "Encabezado", "header",
                         f'<w:pBdr><w:bottom w:val="single" w:sz="4" w:space="1" w:color="000000"/></w:pBdr>'
                         f'<w:tabs><w:tab w:val="right" w:pos="{ANCHO}"/></w:tabs><w:spacing w:after="0"/>',
                         '<w:sz w:val="18"/><w:szCs w:val="18"/>'),
    # Tablas con filetes superior, inferior y bajo el encabezado (booktabs)
    "Table": ('<w:style w:type="table" w:default="1" w:styleId="Table">'
              '<w:name w:val="Table"/><w:basedOn w:val="TableNormal"/><w:qFormat/>'
              '<w:tblPr><w:jc w:val="center"/><w:tblInd w:w="0" w:type="dxa"/>'
              '<w:tblBorders><w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
              '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/></w:tblBorders>'
              '<w:tblCellMar><w:top w:w="20" w:type="dxa"/><w:left w:w="85" w:type="dxa"/>'
              '<w:bottom w:w="20" w:type="dxa"/><w:right w:w="85" w:type="dxa"/></w:tblCellMar></w:tblPr>'
              '<w:tblStylePr w:type="firstRow"><w:rPr><w:b/><w:bCs/></w:rPr><w:tcPr><w:tcBorders>'
              '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/></w:tcBorders>'
              '<w:vAlign w:val="bottom"/></w:tcPr></w:tblStylePr></w:style>'),
}


def main(entrada, salida):
    zin = zipfile.ZipFile(entrada)
    zout = zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED)
    for item in zin.infolist():
        datos = zin.read(item.filename)
        if item.filename == "word/styles.xml":
            s = datos.decode("utf-8")
            s = re.sub(r"<w:rPrDefault>.*?</w:rPrDefault>",
                       f'<w:rPrDefault><w:rPr>{FUENTE}<w:sz w:val="22"/><w:szCs w:val="22"/>'
                       '<w:lang w:val="es-PE" w:eastAsia="en-US" w:bidi="ar-SA"/></w:rPr></w:rPrDefault>',
                       s, flags=re.S)
            s = re.sub(r"<w:pPrDefault>.*?</w:pPrDefault>",
                       '<w:pPrDefault><w:pPr><w:spacing w:after="120"/></w:pPr></w:pPrDefault>',
                       s, flags=re.S)
            for sid, defin in NUEVOS.items():
                s, n = re.subn(r'<w:style [^>]*w:styleId="%s">.*?</w:style>' % sid, defin, s, flags=re.S)
                if n == 0:
                    s = s.replace("</w:styles>", defin + "</w:styles>")
            # Los titulos 4+ y los estilos "Title" tambien en Calibri negro
            s = re.sub(r'w:asciiTheme="majorHAnsi"[^/]*', 'w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri" ', s)
            s = re.sub(r'<w:color w:val="[0-9A-F]+" w:themeColor="accent1"[^/]*/>', '<w:color w:val="000000"/>', s)
            datos = s.encode("utf-8")
        elif item.filename == "word/theme/theme1.xml":
            t = datos.decode("utf-8")
            t = re.sub(r'(<a:(?:major|minor)Font>\s*<a:latin typeface=")[^"]*"', r'\1Calibri"', t)
            datos = t.encode("utf-8")
        elif item.filename == "word/document.xml":
            d = datos.decode("utf-8")
            sect = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
                    '<w:pgMar w:top="1417" w:right="1417" w:bottom="1417" w:left="1417" '
                    'w:header="709" w:footer="709" w:gutter="0"/><w:cols w:space="708"/></w:sectPr>')
            d = re.sub(r"<w:sectPr.*?</w:sectPr>", "", d, flags=re.S)
            d = d.replace("</w:body>", sect + "</w:body>")
            datos = d.encode("utf-8")
        elif item.filename == "word/settings.xml":
            s = datos.decode("utf-8")
            s = s.replace('<w:themeFontLang w:val="en-US" />', '<w:themeFontLang w:val="es-PE" />')
            datos = s.encode("utf-8")
        zout.writestr(item, datos)
    zout.close()


if __name__ == "__main__":
    main(*sys.argv[1:])
