#!/usr/bin/env python3
"""Paso r10 del calculo de E4 (actividad e) del TdR: inventario de las
bases de datos procesadas de los cuatro entregables, y paquete para
entregar al SENAMHI.

El inventario lista cada archivo de data/processed/ (masked/ de E1 y
los productos de E2, E3 y E4) con su tamano, su suma SHA-256 (para
verificar que la copia entregada es identica a la que genero el
pipeline) y el script que lo produce. Es la base del anexo de datos del
estudio final.

Con --paquete arma ademas data/processed/e4/paquete_datos_e1-e4.tar.gz
con los productos de E2, E3 y E4, los READMEs y el inventario. No
incluye masked/ (4.3 GB, campos 2D de E1) ni la exportacion para
uncert_cmip (r09, ~0.4 GB, se regenera en ~1 min): se entrega aparte en disco o
se regenera con ./run.sh; el inventario trae sus sumas de verificacion.
Ni el inventario ni el paquete se versionan en git (repositorio publico,
data/processed/ fuera de git).

Salida: data/processed/e4/inventario_productos.csv
  entregable, archivo, formato, tamano_MB, sha256, generado_por

Uso: python3 scripts_e4/r10_inventario.py [--paquete]
"""
import hashlib
import sys
import tarfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_e4 as c4  # noqa: E402

PROC = c4.ROOT / "data/processed"
CARPETAS = {"E1": PROC / "masked", "E2": PROC / "e2", "E3": PROC / "e3", "E4": PROC / "e4"}
EXCLUIR = {"inventario_productos.csv", "paquete_datos_e1-e4.tar.gz"}

# Script que genera cada producto (prefijo del nombre -> script)
ORIGEN = {
    "E1": [("tos_", "scripts/04_process_to_common_grid.sh + 05_apply_ocean_mask.py (run.sh)"),
           ("ersstv5", "scripts/03_download_ersstv5.sh + 04/05 (run.sh)")],
    "E2": [("indices_enso", "scripts_e2/p01_indices_enso.py"), ("climatologia", "scripts_e2/p02_climatologia.py"),
           ("sesgo", "scripts_e2/p03_sesgo.py"), ("variabilidad", "scripts_e2/p04_variabilidad.py"),
           ("taylor_nino", "scripts_e2/p05_taylor.py"), ("correlacion", "scripts_e2/p06_correlacion.py"),
           ("eventos", "scripts_e2/p07_eventos.py"), ("taylor_compuesto", "scripts_e2/p08_taylor_compuesto.py"),
           ("skill_score", "scripts_e2/p09_skill_score.py"), ("pruebas_eventos", "scripts_e2/p10_pruebas_eventos.py"),
           ("seleccion", "scripts_e2/p11_seleccion.py"), ("model_registry", "scripts/build_model_registry.py")],
    "E3": [("series_cajas", "scripts_e3/q01_series_cajas.py"), ("estado_medio", "scripts_e3/q02_estado_medio.py"),
           ("serie_anual", "scripts_e3/q02_estado_medio.py"), ("cambio_tsm_mapas", "scripts_e3/q03_mapas_cambio.py"),
           ("ciclo_anual", "scripts_e3/q04_ciclo_anual.py"), ("variabilidad", "scripts_e3/q05_variabilidad.py"),
           ("indices_enso", "scripts_e3/q06_indices_futuros.py"), ("eventos", "scripts_e3/q07_eventos_futuros.py"),
           ("cambio_eventos", "scripts_e3/q08_cambio_eventos.py"), ("espectro", "scripts_e3/q09_espectro.py"),
           ("resumen_multimodelo", "scripts_e3/q10_resumen_multimodelo.py"), ("ens_", "scripts_e3/q11_ensamble.py")],
    "E4": [("series_estacionales", "scripts_e4/r01_series_anuales.py"),
           ("senal_residuo", "scripts_e4/r02_ajuste_polinomial.py"),
           ("particion", "scripts_e4/r03_particion.py"), ("senal_escenarios", "scripts_e4/r03_particion.py"),
           ("ruido_obs", "scripts_e4/r03_particion.py"), ("ruido_modelos", "scripts_e4/r03_particion.py"),
           ("toe_", "scripts_e4/r04_stn_toe.py"), ("tod", "scripts_e4/r05_tod.py"),
           ("ruido_enso", "scripts_e4/r06_ruido_enso.py"), ("resumen_", "scripts_e4/r07_resumen.py"),
           ("contraste", "scripts_e4/r07_resumen.py"), ("hipotesis", "scripts_e4/r07_resumen.py"),
           ("mapas_toe_tod", "scripts_e4/r08_mapas.py")],
}


def sha256(path, bloque=1 << 22):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(bloque), b""):
            h.update(b)
    return h.hexdigest()


def origen(ent, nombre):
    if nombre == "README.md":
        return "documentacion"
    for pref, script in ORIGEN[ent]:
        if nombre.startswith(pref):
            return script
    return ""


def main():
    filas = []
    for ent, carpeta in CARPETAS.items():
        if not carpeta.exists():
            print(f"  aviso: falta {carpeta} ({ent})", file=sys.stderr)
            continue
        for p in sorted(carpeta.rglob("*")):
            if not p.is_file() or p.name in EXCLUIR or p.name.startswith("."):
                continue
            gen = ("scripts_e4/r09_exporta_uncert_cmip.py" if "uncert_cmip" in p.parts
                   else origen(ent, p.name))
            filas.append(dict(entregable=ent, archivo=str(p.relative_to(c4.ROOT)), formato=p.suffix.lstrip("."),
                              tamano_MB=round(p.stat().st_size / 2**20, 3), sha256=sha256(p),
                              generado_por=gen))
    inv = pd.DataFrame(filas)
    out = c4.E4_DIR / "inventario_productos.csv"
    inv.to_csv(out, index=False)
    sin = inv[(inv.generado_por == "") & (inv.formato != "md")]
    print(f"Listo: {out} ({len(inv)} archivos)", file=sys.stderr)
    print(inv.groupby("entregable").agg(archivos=("archivo", "size"), MB=("tamano_MB", "sum"))
          .round(1).to_string(), file=sys.stderr)
    if len(sin):
        print(f"  aviso: {len(sin)} archivo(s) sin script de origen asignado: "
              f"{', '.join(sin.archivo.head(8))}", file=sys.stderr)

    if "--paquete" in sys.argv[1:]:
        tar = c4.E4_DIR / "paquete_datos_e1-e4.tar.gz"
        with tarfile.open(tar, "w:gz") as t:
            for _, r in inv[(inv.entregable != "E1") & ~inv.archivo.str.contains("/uncert_cmip/")].iterrows():
                t.add(c4.ROOT / r.archivo, arcname=r.archivo)
            t.add(out, arcname=str(out.relative_to(c4.ROOT)))
        print(f"Paquete: {tar} ({tar.stat().st_size / 2**20:.1f} MB; sin masked/ de E1)", file=sys.stderr)


if __name__ == "__main__":
    main()
