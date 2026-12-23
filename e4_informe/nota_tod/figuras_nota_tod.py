"""Figuras de la nota de una hoja sobre el ToD (ejemplo inventado)."""
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 9})

W = np.round(np.arange(14) * 0.1, 1)
e = np.array([0.3, -0.4, 0.5, -0.2, -0.5, 0.4, 0.1, -0.3, 0.6, -0.4, 0.2, -0.1, -0.3, 0.3])
Y = np.round(0.8 * W + e, 2)
N = len(W)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.7))
# 1: Y frente a W, rectas con ventana corta y larga
a1.scatter(W, Y, s=22, c="k", zorder=3)
for i in range(N):
    a1.annotate(str(i + 1), (W[i], Y[i]), xytext=(3, 3), textcoords="offset points", fontsize=6.5, c="0.4")
for T, c, ls in ((6, "#E69F00", "--"), (12, "#0072B2", "-")):
    r = stats.linregress(W[:T], Y[:T])
    x = np.array([0, W[T - 1]])
    p = stats.t.sf(r.slope / r.stderr, T - 2)
    a1.plot(x, r.intercept + r.slope * x, c=c, ls=ls, lw=1.8,
            label=f"años 1–{T}: a = {r.slope:.2f}, p = {p:.2g}")
a1.set_xlabel("W: calentamiento del trópico (°C)")
a1.set_ylabel("Y: anomalía de la caja (°C)")
a1.set_title("(a) La pendiente se mide contra W", fontsize=9)
a1.set_ylim(-0.45, 1.95)
a1.legend(fontsize=7, frameon=False, loc="upper left")

# 2: valor p de la pendiente al alargar la ventana
Ts = np.arange(3, N + 1)
ps = [stats.t.sf(stats.linregress(W[:T], Y[:T]).slope / stats.linregress(W[:T], Y[:T]).stderr, T - 2) for T in Ts]
cols = ["#0072B2" if p < 0.05 else "0.6" for p in ps]
a2.bar(Ts, ps, color=cols, width=0.7)
a2.axhline(0.05, c="#B2182B", lw=1, ls="--")
a2.text(N + 0.4, 0.06, "0.05", c="#B2182B", fontsize=7, ha="right")
a2.annotate("ToD = año 11", xy=(11, ps[11 - 3]), xytext=(8.3, 0.42), fontsize=8,
            arrowprops=dict(arrowstyle="->", lw=0.8))
a2.set_xticks(Ts)
a2.set_xlabel("T: último año de la ventana [1, T]")
a2.set_ylabel("valor p de la pendiente")
a2.set_title("(b) Se repite la prueba agregando un año", fontsize=9)
fig.tight_layout()
fig.savefig("fig_nota_tod.pdf")
