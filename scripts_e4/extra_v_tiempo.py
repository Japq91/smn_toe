"""Figura auxiliar (no numerada): V(t), V_corr(t) y los valores unicos V_mod y V_obs del factor.
Salida: e4_informe/figuras/e4_v_tiempo.png. Uso (desde la raiz): python3 scripts_e4/extra_v_tiempo.py"""
import sys; sys.path.insert(0, "scripts_e4")
import pandas as pd, xarray as xr, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import common_e4 as c4
D = c4.E4_DIR
rm = xr.open_dataset(D / "ruido_modelos.nc")
ro = pd.read_csv(D / "ruido_obs.csv"); ro = ro[(ro.number == "conjunto") & (ro.estacion == "anual")].set_index("variable")
fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
for ax, (v, nom) in zip(axs, (("nino34", "Niño 3.4"), ("nino12", "Niño 1+2"))):
    a = rm.anio.values
    vt = rm.V_conjunto.sel(variable=v, estacion="anual").values
    vo, vm, f = ro.loc[v, ["V_obs", "V_mod", "razon"]]
    ax.plot(a, vt, c="#0072B2", lw=2, label="$V(t)$: modelos, ajuste 1951–2098, ventana de 30 años")
    ax.plot(a, vt * f, c="#CC79A7", lw=2, label=r"$V_{corr}(t) = V(t) \times V_{obs}/V_{mod}$")
    ax.hlines(vm, 1951, 2025, colors="#0072B2", lw=1.3, ls="--", label="$V_{mod}$: modelos, ajuste 1951–2025, todo el periodo")
    ax.hlines(vo, 1951, 2025, colors="k", lw=1.3, ls="--", label="$V_{obs}$: ERSSTv5, ajuste 1951–2025, todo el periodo")
    ax.text(1953, vm, f"{vm:.3f}", va="bottom", fontsize=8, c="#0072B2")
    ax.text(1953, vo, f"{vo:.3f}", va="bottom", fontsize=8, c="k")
    ax.axvline(2025, c="0.6", lw=0.8, ls=":")
    ax.set_title(f"{nom}, TSM anual (factor = {vo:.3f}/{vm:.3f} = {f:.2f})", fontsize=10)
    ax.set_xlim(1950, 2100); ax.set_ylim(0, None); ax.grid(alpha=0.3)
    ax.set_ylabel("Varianza (°C²)")
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=2, fontsize=8.5, frameon=False)
fig.tight_layout(rect=(0, 0.14, 1, 1))
fig.savefig("e4_informe/figuras/e4_v_tiempo.png", dpi=150)
