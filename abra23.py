# -*- coding: utf-8 -*-
# 2. és 3. ábra (4.3 fejezet)
# 2. ábra: lemondási okok a lemondók körében (n = 53, több válasz is lehetett)
# 3. ábra: mekkora kedvezményért fogadnák el a reklámokat (n = 106)
# a számok az elemzes.py kimenetéből vannak

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "Liberation Serif", "DejaVu Serif"]
plt.rcParams["axes.unicode_minus"] = False

KEK = "#2f5d7c"
SZURKE = "#b8b8b8"


def tengely_beallit(ax, racs):
    ax.grid(axis=racs, color="#dddddd", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#999999")


def szazalek(x):
    # magyar tizedesvessző
    return f"{x:.1f}%".replace(".", ",")


# ---- 2. ábra ----
okok = [
    ("Túl drágának találtam", 27),
    ("Kevés új, számomra érdekes tartalom", 25),
    ("Megnéztem, amit akartam", 23),
    ("Áremelés miatt", 18),
    ("Túl sok előfizetésem volt", 16),
    ("Nehezen találtam meg a tartalmat", 13),
    ("A fiókmegosztás korlátozása", 9),
    ("Reklámok bevezetése", 8),
    ("Más szolgáltatásra váltottam", 7),
    ("Átmeneti ok", 7),
    ("Egyéb", 3),
]
n_lemondo = 53

okok = okok[::-1]   # a leggyakoribb kerüljön felülre
cimkek = [ok for ok, db in okok]
darab = [db for ok, db in okok]
arany = [db / n_lemondo * 100 for db in darab]

fig, ax = plt.subplots(figsize=(6.3, 4.0))
ax.barh(range(len(okok)), arany, height=0.62, color=KEK, edgecolor="none")
for i in range(len(okok)):
    ax.text(arany[i] + 0.9, i, szazalek(arany[i]) + f" ({darab[i]})",
            va="center", ha="left", fontsize=7.5, color="#333333")
ax.set_yticks(range(len(okok)))
ax.set_yticklabels(cimkek, fontsize=8)
ax.set_xlabel("A lemondók aránya (%)", fontsize=9)
ax.set_xlim(0, max(arany) * 1.30)
ax.tick_params(axis="x", labelsize=8)
tengely_beallit(ax, "x")
fig.tight_layout()
fig.savefig("abra2_lemondasi_okok.png", dpi=300)
plt.close(fig)


# ---- 3. ábra ----
# növekvő sorrend, a végén akik semennyiért nem fogadnák el
kedvezmeny = [
    ("Legalább\n10%", 8),
    ("Legalább\n20%", 20),
    ("Legalább\n30%", 18),
    ("Legalább 40%\nvagy több", 26),
    ("Semmilyen\nkedvezményért\nnem fogadná el", 34),
]
n_ossz = 106

cimkek = [k for k, db in kedvezmeny]
darab = [db for k, db in kedvezmeny]
arany = [db / n_ossz * 100 for db in darab]
# a piaci kedvezmény (14-19%) csak az első kategóriának elég, azt kiemelem
szinek = [KEK, SZURKE, SZURKE, SZURKE, SZURKE]

fig, ax = plt.subplots(figsize=(6.3, 3.8))
ax.bar(range(len(kedvezmeny)), arany, width=0.62, color=szinek, edgecolor="none")
for i in range(len(kedvezmeny)):
    ax.text(i, arany[i] + 0.7, szazalek(arany[i]) + f"\n({darab[i]})",
            ha="center", va="bottom", fontsize=7.5, color="#333333")

# piaci kedvezmény jelölése az 1. és 2. oszlop között
ax.axvline(0.5, color="#c0504d", linewidth=1.1, linestyle="--")
ax.text(0.58, max(arany) * 1.02,
        "A piacon kínált kedvezmény\n(RTL+ 14,3%, SkyShowtime 18,8%)",
        fontsize=7.5, color="#c0504d", va="top", ha="left")

ax.set_xticks(range(len(kedvezmeny)))
ax.set_xticklabels(cimkek, fontsize=8)
ax.set_ylabel("A válaszadók aránya (%)", fontsize=9)
ax.set_ylim(0, max(arany) * 1.30)
ax.tick_params(axis="y", labelsize=8)
tengely_beallit(ax, "y")
fig.tight_layout()
fig.savefig("abra3_elvart_kedvezmeny.png", dpi=300)
plt.close(fig)

print("kész: abra2_lemondasi_okok.png, abra3_elvart_kedvezmeny.png")
