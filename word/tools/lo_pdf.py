"""Exporta el .docx a PDF con LibreOffice, actualizando antes el indice y los
campos (como hace Word al abrirlo con <w:updateFields>).

Se ejecuta con el Python de LibreOffice (program/python), que trae uno:
  program/python lo_pdf.py <soffice> <entrada.docx> <salida.pdf> <perfil_dir>
"""
import os
import subprocess
import sys
import time

import uno
from com.sun.star.beans import PropertyValue


def prop(nombre, valor):
    p = PropertyValue()
    p.Name, p.Value = nombre, valor
    return p


def main(soffice, entrada, salida, perfil):
    tubo = "lo_pdf_%d" % os.getpid()
    proc = subprocess.Popen([soffice, "--headless", "--invisible", "--norestore",
                             "-env:UserInstallation=" + uno.systemPathToFileUrl(perfil),
                             "--accept=pipe,name=%s;urp;" % tubo])
    try:
        local = uno.getComponentContext()
        resolver = local.ServiceManager.createInstanceWithContext(
            "com.sun.star.bridge.UnoUrlResolver", local)
        for _ in range(120):
            try:
                ctx = resolver.resolve("uno:pipe,name=%s;urp;StarOffice.ComponentContext" % tubo)
                break
            except Exception:
                time.sleep(0.5)
        else:
            sys.exit("lo_pdf: no se pudo conectar con LibreOffice")
        desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        doc = desktop.loadComponentFromURL(uno.systemPathToFileUrl(os.path.abspath(entrada)),
                                           "_blank", 0, (prop("Hidden", True),))
        for _ in range(2):          # 2 vueltas: el indice cambia la paginacion
            doc.getTextFields().refresh()
            indices = doc.getDocumentIndexes()
            for i in range(indices.getCount()):
                indices.getByIndex(i).update()
            doc.refresh()
        doc.storeToURL(uno.systemPathToFileUrl(os.path.abspath(salida)),
                       (prop("FilterName", "writer_pdf_Export"),))
        doc.close(True)
        try:
            desktop.terminate()
        except Exception:
            pass
    finally:
        try:
            proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == "__main__":
    main(*sys.argv[1:])
