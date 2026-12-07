"""Gera `ui/assets/bsfc_lps.png`: figura ilustrativa do mapa de BSFC e do deslocamento do
ponto de operação (LPS) mostrada na T29, no espírito da Figura 2.2 da tese.

O mapa é sintético (uma bacia elíptica em torno da ilha de maior eficiência): serve para
explicar o conceito e não entra em nenhum cálculo. Ferramenta de desenvolvimento; usa o
matplotlib, que não é dependência do aplicativo.

    python tools/make_lps_figure.py
"""

from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "ui", "assets", "bsfc_lps.png")

ILHA = (2800.0, 145.0)                        # rpm, N·m
SEM_LPS = [(1350, 45), (2100, 74), (2750, 75), (3400, 92)]
COM_LPS = [(1950, 106), (2400, 119), (2900, 128), (3350, 147)]


def bsfc(rpm, torque):
    """g/kWh: 220 na ilha, crescendo para longe dela; mais íngreme em carga baixa."""
    x = (rpm - ILHA[0]) / 1700.0
    y = (torque - ILHA[1]) / 95.0
    carga_baixa = np.clip((ILHA[1] - torque) / 120.0, 0, None)
    return 220.0 + 85.0 * (x ** 2 + 1.2 * y ** 2 + 0.25 * x * y) + 40.0 * carga_baixa ** 2


def main() -> None:
    rpm, tq = np.meshgrid(np.linspace(1000, 5000, 300), np.linspace(25, 225, 300))
    z = np.clip(bsfc(rpm, tq), 220, 320)
    niveis = [220, 225, 230, 240, 250, 260, 280, 300, 320]

    fig, ax = plt.subplots(figsize=(8.6, 5.4), dpi=150)
    cf = ax.contourf(rpm, tq, z, levels=niveis, cmap="Blues_r")
    ax.contour(rpm, tq, z, levels=niveis, colors="#26324a", linewidths=0.6)
    barra = fig.colorbar(cf, ax=ax, pad=0.02)
    barra.set_label("BSFC (g/kWh)")

    ax.plot(*ILHA, marker="*", markersize=15, color="white", markeredgecolor="#26324a",
            zorder=5)
    ax.annotate("Highest-efficiency island", ILHA, xytext=(3250, 185), fontsize=9,
                arrowprops=dict(arrowstyle="->", color="#26324a"),
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#26324a", lw=0.6))
    for (x0, y0), (x1, y1) in zip(SEM_LPS, COM_LPS):
        ax.annotate("", (x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color="#e8890c", lw=2), zorder=4)
    ax.scatter(*zip(*SEM_LPS), s=70, color="#d62728", edgecolor="#26324a", zorder=6,
               label="Operating point, conventional engine (ICEV)")
    ax.scatter(*zip(*COM_LPS), s=70, color="#ffd23f", edgecolor="#26324a", zorder=6,
               label="Operating point with load point shifting (hybrid)")
    ax.plot([], [], color="#e8890c", lw=2, label="Shift: the electric machine adds load")

    ax.set_xlim(1000, 5000)
    ax.set_ylim(25, 225)
    ax.set_xlabel("Engine speed (rpm)")
    ax.set_ylabel("Engine torque / load (N·m)")
    ax.set_title("BSFC map and load point shifting (LPS) — illustrative", fontsize=12,
                 fontweight="bold")
    ax.legend(loc="upper left", fontsize=8, framealpha=0.95)
    fig.text(0.01, 0.01, "Synthetic map for illustration only; the calculator uses the "
             "efficiency factors in the table below, not an engine map.", fontsize=7.5,
             color="#555555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT)
    print("gravado:", OUT)


if __name__ == "__main__":
    main()
