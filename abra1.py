# -*- coding: utf-8 -*-
# 1. ábra (4.1 fejezet): havi díjak 2024 decemberében és 2026. nov. 20-án
# 2026-os árak: saját díjgyűjtő táblázat (2026.11.20.)
# 2024-es árak: NMHH (2025), 33. o., 7. ábra

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

# Times New Roman, mint a dolgozatban (ha nincs meg, a következő serif)
plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "Liberation Serif", "DejaVu Serif"]
plt.rcParams["axes.unicode_minus"] = False

# szolgáltatás, csomag, 2024 dec., 2026 nov.
adatok = [
    ("Netflix", "Prémium", 5090, 5690),
    ("Disney+", "Prémium", 3890, 4890),
    ("HBO Max", "Prémium", 3890, 4590),
    ("Netflix", "Standard", 3990, 4490),
    ("SkyShowtime", "Prémium", 3999, 4390),
    ("HBO Max", "Standard", 2790, 3490),
    ("RTL+", "Premium", 2990, 3490),
    ("Netflix", "Alap", 2890, 3190),
    ("SkyShowtime", "Standard", 2799, 3190),
    ("Disney+", "Standard", 2490, 2990),
    ("Apple TV", "Egységes csomag", 2790, 2790),
    ("SkyShowtime", "Standard reklámokkal", 1999, 2590),
    ("Amazon Prime Video", "Prime", 1900, 1900),
]

# barh alulról rajzol, így megfordítom, hogy a legdrágább legyen felül
adatok = adatok[::-1]

cimkek = []
ar2024 = []
ar2026 = []
for szolg, csomag, regi, uj in adatok:
    cimkek.append(f"{szolg} – {csomag}")
    ar2024.append(regi)
    ar2026.append(uj)

y = list(range(len(adatok)))
h = 0.38

fig, ax = plt.subplots(figsize=(6.3, 5.3))
ax.barh([i + h / 2 for i in y], ar2024, height=h, color="#b8b8b8",
        edgecolor="none", label="2024. december")
ax.barh([i - h / 2 for i in y], ar2026, height=h, color="#2f5d7c",
        edgecolor="none", label="2026. november 20.")

# százalékos változás a sávok mellé
for i in y:
    valt = ar2026[i] / ar2024[i] - 1
    if abs(valt) < 0.0005:
        felirat = "változatlan"
    else:
        felirat = f"{valt:+.1%}".replace(".", ",")
    ax.text(max(ar2024[i], ar2026[i]) + 90, i, felirat, va="center", ha="left",
            fontsize=7.5, color="#333333")

ax.set_yticks(y)
ax.set_yticklabels(cimkek, fontsize=8)
ax.set_xlabel("Havi bruttó díj (Ft)", fontsize=9)
ax.set_xlim(0, max(ar2026) * 1.17)
ax.tick_params(axis="x", labelsize=8)
# ezres tagolás szóközzel
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v):,}".replace(",", " ")))
ax.grid(axis="x", color="#dddddd", linewidth=0.6)
ax.set_axisbelow(True)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.spines["left"].set_visible(False)
ax.spines["bottom"].set_color("#999999")
ax.legend(loc="lower right", frameon=False, fontsize=8)

fig.tight_layout()
fig.savefig("abra1_havidijak.png", dpi=300)
print("kész: abra1_havidijak.png")
