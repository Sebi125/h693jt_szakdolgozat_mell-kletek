# -*- coding: utf-8 -*-
# Szakdolgozat - a kérdőív adatainak elemzése
# (videóstreaming árazás, előfizetéses fáradtság)
# kell hozzá: pandas, scipy, statsmodels, openpyxl

import pandas as pd
from scipy.stats import pearsonr, ttest_ind
import statsmodels.formula.api as smf

FAJL = "streaming_valaszok.xlsx"
ATT_HELYES = 4    # az ellenőrző kérdésnél a 4-est kellett bejelölni
MIN_IDO = 120     # mp, az (a) ágon
MIN_IDO_B = 60    # mp, a (b) ág rövidebb, ott elég 1 perc

kimenet = []

def kiir(s=""):
    print(s)
    kimenet.append(s)


nyers = pd.read_excel(FAJL)

# az oszlopnevek a teljes kérdésszövegek, ezért egy részlet alapján keresem meg őket
def oszlop(resz):
    for nev in nyers.columns:
        if resz.lower() in str(nev).lower():
            return nyers[nev]
    raise KeyError(resz)

# a Forms szövegként adja a válaszokat (pl. "4 – Egyetértek", "6 vagy több"),
# ebből csak az első számjegy kell
def szam(valasz):
    s = str(valasz).replace("\xa0", " ").strip()
    if s[:1].isdigit():
        return int(s[0])
    return None

def csoport(valasz):
    if "Jelenleg legalább egy" in valasz:
        return "a"
    elif "Jelenleg nem fizetek" in valasz:
        return "b"
    return "c"


# Likert-tételek: kód -> részlet a kérdés szövegéből
TETELEK = {
    "PF1": "észszerű áron vehetem igénybe",
    "PF2": "elfogadható áron vehetem igénybe",
    "PF3": "szokásos díjszintjének",
    "SC1": "jelentős erőfeszítésbe kerül megtalálni",
    "SC2": "sok időbe telik megtalálni",
    "SC3": "érdeklődésemnek",
    "SF1": "nem gazdaságosak",
    "SF2": "néha túlzottnak tűnik",
    "SF3": "anyagilag megterhelők",
    "FG1": "használata gyakran kifáraszt",
    "FG2": "kezelése megterhelő",
    "OVW": "Túlterhel az elérhető",
    "ATT": "jelölje be a 4-es választ",
    "CP1": "összevetem az általam fizetett",
    "CP2": "nem igazolják kellőképpen",
    "CP3": "sokfélesége kellőképpen igazolja",
    "IDM1": "Hajlandó vagyok csökkenteni",
    "IDM2": "Szándékozom lemondani",
    "IDM3": "Hajlok arra, hogy csökkentsem",
    "AF1": "igazságtalannak tartom",
    "AF2": "nem látok elfogadható indokot",
    "AF3": "kihasználására törekednek",
}

SKALAK = {
    "PF": ["PF1", "PF2", "PF3"],
    "SC": ["SC1", "SC2", "SC3"],
    "SF": ["SF1", "SF2", "SF3"],
    "FG": ["FG1", "FG2", "OVW"],
    "CP": ["CP1", "CP2", "CP3"],
    "IDM": ["IDM1", "IDM2", "IDM3"],
    "AF": ["AF1", "AF2", "AF3"],
}

d = pd.DataFrame()
d["ido"] = pd.to_numeric(oszlop("Kitöltési idő"), errors="coerce")
d["csoport"] = oszlop("melyik igaz Önre").astype(str).apply(csoport)
d["elofizetesek"] = oszlop("Összesen hány fizetős").map(szam)
d["lemondasok"] = oszlop("mondott le az elmúlt").map(szam)
d["nem"] = oszlop("Neme").astype(str)
d["kor"] = oszlop("Életkora").astype(str)
d["tevekenyseg"] = oszlop("fő tevékenysége").astype(str)
for kod in TETELEK:
    d[kod] = oszlop(TETELEK[kod]).map(szam)

# korcsoport számmal, a regresszióban kontrollnak
korsavok = {"18–24 év": 1, "25–34 év": 2, "35–44 év": 3, "45–54 év": 4, "55 év vagy több": 5}
d["korszam"] = d["kor"].map(korsavok)

# a havi költés is sávokban jött, ezt is sorszámmá alakítom
koltsegsavok = {"2 000 Ft alatt": 1, "2 000–3 999 Ft": 2, "4 000–5 999 Ft": 3,
                "6 000–7 999 Ft": 4, "8 000–9 999 Ft": 5, "10 000 Ft vagy több": 6}
d["koltsegsav"] = oszlop("mennyit költ").map(koltsegsavok)

# a két többválasztós kérdés nyers szövege az ábrákhoz
d["lemondas_oka"] = oszlop("Mi volt a lemondás oka").astype(str).fillna("")
d["elvart_kedvezmeny"] = oszlop("hány százalékos havi díjkedvezmény").astype(str).fillna("")


# ---- adattisztítás ----
kiir("1. ADATTISZTÍTÁS")
kiir(f"Beolvasott beküldés: {len(d)}")
d["kizarva"] = None

def kizar(feltetel, ok):
    # akit már egy korábbi ok miatt kiszűrtem, azt nem számolom újra
    uj = feltetel & d["kizarva"].isna()
    d.loc[uj, "kizarva"] = ok
    kiir(f"  kizárva – {ok}: {uj.sum()}")

kizar(d["csoport"] == "c", "nincs és nem is volt előfizetése")
kizar((d["csoport"] == "a") & (d["ATT"] != ATT_HELYES), "elrontotta az ellenőrző kérdést")
kizar((d["csoport"] == "a") & (d["ido"] < MIN_IDO), "két percnél gyorsabb kitöltés")
kizar((d["csoport"] == "b") & (d["ido"] < MIN_IDO_B), "egy percnél gyorsabb kitöltés")
kizar(d.duplicated(subset=list(TETELEK)), "azonos válaszmintázat")

e = d[d["kizarva"].isna()].copy()     # összes érvényes
a = e[e["csoport"] == "a"].copy()     # csak a jelenlegi előfizetők
kiir(f"Érvényes válasz: {len(e)} (ebből jelenlegi előfizető: {len(a)})")
kiir(f"Kitöltési idő a jelenlegi előfizetőknél: medián {a['ido'].median():.0f} mp, "
     f"átlag {a['ido'].mean():.0f} mp")


# ---- leíró statisztika ----
kiir("\n2. LEÍRÓ STATISZTIKA")
for valtozo, cim in [("nem", "Nem"), ("kor", "Életkor"), ("tevekenyseg", "Fő tevékenység")]:
    kiir(f"  {cim}:")
    gyak = e[valtozo].value_counts()
    for ertek in gyak.index:
        db = gyak[ertek]
        kiir(f"    {ertek:<40} {db:>4} fő ({db / len(e) * 100:.1f}%)")
kiir(f"  Előfizetések száma: átlag {a['elofizetesek'].mean():.2f}, "
     f"medián {a['elofizetesek'].median():.0f}")

# skálaérték = a tételek átlaga
for nev, tetelek in SKALAK.items():
    e[nev] = e[tetelek].mean(axis=1)
    a[nev] = a[tetelek].mean(axis=1)

# mondott-e le valamit az elmúlt 12 hónapban (a b ágon mindenki igen)
e["lemondott"] = ((e["csoport"] == "b") | (e["lemondasok"] >= 1)).astype(int)
a["lemondott"] = (a["lemondasok"] >= 1).astype(int)


# ---- megbízhatóság ----
kiir("\n3. A SKÁLÁK MEGBÍZHATÓSÁGA ÉS ÁTLAGA")

def cronbach_alfa(x):
    x = x.dropna()
    k = x.shape[1]
    return k / (k - 1) * (1 - x.var(ddof=1).sum() / x.sum(axis=1).var(ddof=1))

kiir(f"  {'skála':<6}{'alfa':>8}{'átlag':>8}{'szórás':>9}")
for nev, tetelek in SKALAK.items():
    # az AF kérdéseket a b ág is megkapta, ezért ott a teljes mintát nézem
    if nev == "AF":
        minta = e
    else:
        minta = a
    alfa = cronbach_alfa(minta[tetelek])
    kiir(f"  {nev:<6}{alfa:>8.3f}{minta[nev].mean():>8.2f}{minta[nev].std():>9.2f}")


# ---- korrelációk, t-próbák ----
kiir("\n4. KORRELÁCIÓK (Pearson-féle r és p-érték)")
valtozok = ["SC", "SF", "FG", "CP", "IDM", "PF", "AF", "elofizetesek"]
for i in range(len(valtozok)):
    for j in range(i + 1, len(valtozok)):
        x, y = valtozok[i], valtozok[j]
        parok = a[[x, y]].dropna()
        r, p = pearsonr(parok[x], parok[y])
        kiir(f"  {x:<13}–{y:<13} r = {r:5.2f}   p = {p:.3f}")

kiir("\n   További összefüggések, amelyeket a 4.3 alfejezet említ")

def korrelal(adat, x, y, cim):
    parok = adat[[x, y]].dropna()
    r, p = pearsonr(parok[x], parok[y])
    kiir(f"  {cim:<42} r = {r:6.3f}   p = {p:.3f}")

korrelal(a, "FG", "lemondasok", "fáradtság – korábbi lemondások száma")
korrelal(a, "AF", "lemondasok", "áremelés igazságtalansága – lemondások száma")
korrelal(a, "koltsegsav", "FG", "havi költségsáv – fáradtság")
korrelal(a, "koltsegsav", "elofizetesek", "havi költségsáv – előfizetések száma")
korrelal(a, "AF", "korszam", "áremelés igazságtalansága – életkori sáv")

kiir("\n   Csoportösszehasonlítás (kétmintás t-próba)")

def tproba(adat, valtozo, cim):
    lemondok = adat.loc[adat["lemondott"] == 1, valtozo].dropna()
    tobbiek = adat.loc[adat["lemondott"] == 0, valtozo].dropna()
    t, p = ttest_ind(lemondok, tobbiek, equal_var=False)   # Welch
    kiir(f"  {cim}: lemondók {lemondok.mean():.2f} – nem lemondók {tobbiek.mean():.2f}; "
         f"t = {t:.2f}, p = {p:.3f}")

tproba(e, "AF", "AF a teljes mintán")
tproba(a, "FG", "FG a jelenlegi előfizetőknél")


# ---- regressziók ----
kiir("\n5. LINEÁRIS REGRESSZIÓ")
modellek = [
    ("1. modell – mi magyarázza a fáradtságot?",
     "FG ~ SC + SF + elofizetesek + korszam"),
    ("2. modell – mi magyarázza a lemondási szándékot?",
     "IDM ~ FG + AF + elofizetesek + korszam"),
    ("3. modell – ugyanaz a csatolással kiegészítve",
     "IDM ~ FG + CP + AF + elofizetesek + korszam"),
]
for cim, keplet in modellek:
    m = smf.ols(keplet, data=a).fit()
    kiir(f"\n  {cim}")
    kiir(f"  {keplet}  (n = {int(m.nobs)})")
    kiir(f"  R² = {m.rsquared:.3f}, korrigált R² = {m.rsquared_adj:.3f}")
    for v in m.params.index:
        kiir(f"    {v:<15} B = {m.params[v]:6.3f}   p = {m.pvalues[v]:.3f}")

# ---- az ábrák adatai ----
kiir("\n6. A 2. ÉS A 3. ÁBRA ADATAI")

# 2. ábra: a lemondás okai – többválasztós, a válaszokat pontosvessző választja el
OKOK = ["Túl drágának találtam", "Áremelés miatt", "Kevés új",
        "Megnéztem, amit akartam", "Nehezen találtam meg", "Túl sok előfizetésem",
        "Más szolgáltatásra váltottam", "Reklámok bevezetése",
        "fiókmegosztás korlátozása", "Átmeneti ok"]

valaszok = e["lemondas_oka"].str.strip()
lemondok = valaszok[(valaszok != "") & (valaszok != "nan")]
kiir(f"  2. ábra – a lemondás okai (n = {len(lemondok)} lemondó, több válasz is adható)")

gyakorisag = {ok: 0 for ok in OKOK}
egyeb = 0
for sor in lemondok:
    for valasz in [v.strip() for v in sor.split(";") if v.strip()]:
        talalt = False
        for ok in OKOK:
            if ok in valasz:
                gyakorisag[ok] += 1
                talalt = True
                break
        if not talalt:          # a szabad szöveges válaszok az "Egyéb" kategóriába kerülnek
            egyeb += 1
gyakorisag["Egyéb"] = egyeb

for ok in sorted(gyakorisag, key=lambda k: -gyakorisag[k]):
    db = gyakorisag[ok]
    kiir(f"    {ok:<32} {db:>3} ({db / len(lemondok) * 100:.1f}%)")

# 3. ábra: mekkora kedvezményért fogadnák el a reklámokat
SORREND = ["Legalább 10%", "Legalább 20%", "Legalább 30%",
           "Legalább 40%", "Semmilyen kedvezményért"]
kiir(f"\n  3. ábra – elvárt díjkedvezmény (n = {len(e)})")
for kategoria in SORREND:
    db = int(e["elvart_kedvezmeny"].str.contains(kategoria, regex=False).sum())
    kiir(f"    {kategoria:<32} {db:>3} ({db / len(e) * 100:.1f}%)")

# ---- gyakorisági megoszlások ----
kiir("\n7. GYAKORISÁGI MEGOSZLÁSOK")

def gyakorisag(cim, reszlet, minta, tobbvalaszos=False):
    """Egy kérdés válaszainak darabszáma és aránya. A többválasztós kérdéseknél
    a Forms pontosvesszővel fűzi össze a bejelölt opciókat."""
    oszl = oszlop(reszlet).reindex(minta.index).astype(str).fillna("")
    valaszok = oszl[(oszl != "") & (oszl != "nan")]
    kiir(f"\n  {cim} (n = {len(valaszok)})")
    szamlalo = {}
    for sor in valaszok:
        darabok = [x.strip() for x in sor.split(";")] if tobbvalaszos else [sor.strip()]
        for x in darabok:
            if x:
                szamlalo[x] = szamlalo.get(x, 0) + 1
    for kulcs in sorted(szamlalo, key=lambda k: -szamlalo[k]):
        db = szamlalo[kulcs]
        kiir(f"    {kulcs[:46]:<48}{db:>4} ({db / len(valaszok) * 100:.1f}%)")

gyakorisag("Melyik szolgáltatásra fizet elő", "melyekre fizet jelenleg", a, tobbvalaszos=True)
gyakorisag("Fiókmegosztás", "Melyik állítás igaz Önre", a)
gyakorisag("Havi költés", "mennyit költ", a)
gyakorisag("Elérés távközlési csomagban", "Elér-e valamelyik", a)
gyakorisag("15–20%-os áremelés esetén", "emeli a havi díját", a)
gyakorisag("Hány előfizetést mondott le", "mondott le az elmúlt", a)
gyakorisag("Előfizetett-e újra", "Előfizetett-e újra", e)
gyakorisag("Tudott a reklámos csomagokról", "olcsóbb, reklámokat tartalmazó", e)
gyakorisag("Használ reklámos csomagot", "Használ vagy használt-e", e)

kiir("\n  A semleges középérték (3) fölé került válaszadók aránya")
for nev in SKALAK:
    minta = e if nev == "AF" else a
    ertekek = minta[nev].dropna()
    kiir(f"    {nev:<6}{(ertekek > 3).mean() * 100:>8.1f}%   (n = {len(ertekek)})")

kiir("\n  Egytételes állítások átlaga és az egyetértők aránya (4-es vagy 5-ös válasz)")
for kod, reszlet, cim, minta in [
        ("ROT", "sorozat vagy műsor miatt előfizetek", "sorozat miatti ki- és visszalépés", e),
        ("RK4", "reklámok elfogadásával el lehetne kerülni", "inkább a reklámot választaná", e)]:
    ertekek = oszlop(reszlet).reindex(minta.index).map(szam).dropna()
    if len(ertekek):
        kiir(f"    {cim:<40} átlag {ertekek.mean():.2f}, egyetért "
             f"{(ertekek >= 4).mean() * 100:.1f}% (n = {len(ertekek)})")

with open("eredmenyek.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(kimenet))
print("\nAz eredmények az eredmenyek.txt fájlba is bekerültek.")
