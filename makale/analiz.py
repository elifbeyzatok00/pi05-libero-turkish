"""Makaledeki sayıları ve şekilleri sonuclar/ klasöründeki ham verilerden üretir.

Kullanım:  python makale/analiz.py [şekil klasörü]
Gerekenler: pandas, scipy, matplotlib, opencv-python
"""
import sys
from math import sqrt
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch
from scipy.stats import binomtest

KOK = Path(__file__).resolve().parent.parent
VERI = KOK / "sonuclar"
CIKTI = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "sekiller"
MAVI, TURUNCU, KOYU, GRI, ACIK = "#257de0", "#f47230", "#191919", "#666666", "#dddddd"

# Dong ve ark. (ACL 2026), Tablo 1(b): pi0.5, LIBERO-Goal, başarı (%)
DONG = {"İngilizce": 97.6, "Çince": 16.8, "Tayca": 14.8, "İspanyolca": 14.2, "Fransızca": 13.6, "Vietnamca": 13.6,
        "Portekizce": 13.4, "Japonca": 12.8, "Arapça": 12.8, "Korece": 11.4}


def wilson(k, n, z=1.959964):
    p, d = k / n, 1 + z * z / n
    orta, yari = (p + z * z / (2 * n)) / d, z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * p, 100 * (orta - yari), 100 * (orta + yari)


def yaz(ad, x):
    print(f"{ad:42} {int(x.sum())}/{len(x)}  %{{:.1f}} [{{:.1f}}; {{:.1f}}]".format(*wilson(int(x.sum()), len(x))))


def mcnemar(a, b):
    kayip, kazanc = int((a > b).sum()), int((a < b).sum())
    return kayip, kazanc, float(binomtest(kayip, kayip + kazanc).pvalue)


def istatistik():
    s = pd.read_csv(VERI / "sonuclar.csv")
    t = s.pivot(index=["gorev", "deneme"], columns="kosul", values="basari")
    ana = t[["en", "tr"]].dropna().astype(int)       # görev başına ilk 5 deneme, eşleştirilmiş
    uc = t.dropna().astype(int)                      # çevirinin gerçekten çalıştırıldığı görevler: 4, 5, 9
    print(f"Toplam deneme: {len(s)} | süre: {s.sure_sn.sum() / 3600:.1f} saat\n")
    yaz("en, tüm denemeler", t.en.dropna())
    yaz("en, eşleştirilmiş 50", ana.en)
    yaz("tr, eşleştirilmiş 50", ana.tr)
    for k in uc:
        yaz(f"{k}, görev 4-5-9", uc[k])
    print("\nMcNemar (kayıp, kazanç, p)")
    print("  en -> tr, n=50        ", mcnemar(ana.en, ana.tr))
    print("  tr_ceviri -> tr, n=15 ", mcnemar(uc.tr_ceviri, uc.tr))
    print("  en -> tr_ceviri, n=15 ", mcnemar(uc.en, uc.tr_ceviri))
    g = ana.groupby("gorev").sum()
    dusen = int((g.en > g.tr).sum())
    print(f"İşaret testi: {dusen}/10 görevde düşüş, p = {binomtest(dusen, 10).pvalue:.4f}")
    print(f"en 46/50, yayımlanan %98'e karşı tek yönlü p = {binomtest(int(ana.en.sum()), 50, .98, alternative='less').pvalue:.3f}")
    print(f"tr 7/50, %10'a karşı iki yönlü p = {binomtest(int(ana.tr.sum()), 50, .10).pvalue:.2f}")
    print("\nGörev başına başarılı deneme (5 üzerinden; tr_ceviri yalnızca çalıştırılan görevler)")
    print(g.join(uc.groupby("gorev").tr_ceviri.sum()).to_string())
    return ana


def sekil_akis():
    fig, ax = plt.subplots(figsize=(3.45, 2.05))
    ax.set(xlim=(-.5, 100.5), ylim=(3, 63)); ax.axis("off")

    def kutu(x, y, w, h, metin, kenar=GRI, dolgu="white"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.6", fc=dolgu, ec=kenar, lw=.9))
        ax.text(x + w / 2, y + h / 2, metin, ha="center", va="center", fontsize=6, color=KOYU, linespacing=1.25)

    def ok(x0, y0, x1, y1):
        ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", lw=.9, color=GRI, shrinkA=0, shrinkB=0, mutation_scale=7))

    kutu(0, 45, 23, 12, "İngilizce komut\n(en)")
    kutu(0, 26, 23, 12, "Türkçe komut\n(tr)")
    kutu(0, 7, 23, 12, "Türkçe komut\n(tr_ceviri)")
    kutu(28, 7, 20, 12, "TR→EN\nçeviri modeli")
    kutu(55, 23, 17, 18, "π0.5\n(sabit\nağırlıklar)", kenar=MAVI, dolgu="#eaf2fc")
    kutu(83, 23, 17, 18, "LIBERO-\nGoal\n(≤300 adım)")
    kutu(45, 52, 55, 9, "2 kamera görüntüsü + robot durumu")
    ok(23, 51, 55, 38); ok(23, 32, 55, 32); ok(23, 13, 28, 13); ok(48, 13, 55, 26)
    ok(72, 32, 83, 32); ok(63.5, 52, 63.5, 41); ok(91.5, 41, 91.5, 52); ok(91.5, 23, 91.5, 16)
    ax.text(77.2, 34, "eylem", ha="center", va="bottom", fontsize=5.5, color=GRI)
    ax.text(91.5, 14.5, "başarı (0/1)", ha="center", va="top", fontsize=6, color=KOYU)
    kaydet(fig, "sekil1_akis")


def sekil_diller(ana):
    fig, ax = plt.subplots(figsize=(3.45, 2.75))
    satir = [("İngilizce", ana.en), ("Türkçe", ana.tr)]
    y = 0
    for ad, x in satir:
        p, a, u = wilson(int(x.sum()), len(x))
        ax.plot([a, u], [y, y], color=MAVI, lw=2, solid_capstyle="round", zorder=2)
        ax.plot(p, y, "o", ms=6.5, color=MAVI, mec="white", mew=1, zorder=3)
        ax.text(u + 2 if ad == "Türkçe" else a - 2, y, f"{p:.1f}".replace(".", ","), va="center",
                ha="left" if ad == "Türkçe" else "right", fontsize=7, color=KOYU)
        y += 1
    y += .5
    for ad, p in DONG.items():
        ax.plot(p, y, "D", ms=5, color=TURUNCU, mec="white", mew=.8, zorder=3)
        ax.text(p + (3 if p < 50 else -3), y, f"{p:.1f}".replace(".", ","), va="center", ha="left" if p < 50 else "right", fontsize=7, color=KOYU)
        y += 1
    ax.axhline(1.75, color=ACIK, lw=.8)
    ax.set_yticks([0, 1] + [i + 2.5 for i in range(len(DONG))], ["İngilizce", "Türkçe"] + list(DONG), fontsize=7, color=KOYU)
    ax.set(xlim=(0, 100), ylim=(y - .4, -.6)); ax.set_xlabel("LIBERO-Goal başarı oranı (%)", fontsize=7, color=KOYU)
    ax.tick_params(axis="x", labelsize=7, colors=GRI, length=0); ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color="#eeeeee", lw=.7); ax.set_axisbelow(True)
    for k in ax.spines.values():
        k.set_visible(False)
    ax.plot([], [], "o", ms=5.5, color=MAVI, label="Bu çalışma (%95 GA)"); ax.plot([], [], "D", ms=4.5, color=TURUNCU, label="Dong ve ark. (2026)")
    ax.legend(loc="center", bbox_to_anchor=(.62, .52), fontsize=7, frameon=False, labelcolor=KOYU)
    kaydet(fig, "sekil3_diller")


def son_kare(gorev, kosul):
    c = cv2.VideoCapture(str(VERI / "videolar" / f"libero_goal_g{gorev}_{kosul}.mp4"))
    son = None
    while True:
        var, kare = c.read()
        if not var:
            return cv2.cvtColor(son, cv2.COLOR_BGR2RGB)
        son = kare


def sekil_kareler():
    secim = [(0, "Dolabın orta\nçekmecesini aç"), (4, "Kaseyi dolabın\nüstüne koy"), (8, "Kaseyi\ntabağa koy"), (9, "Şarap şişesini\nrafa koy")]
    fig, ax = plt.subplots(2, 4, figsize=(7.1, 3.75))
    for j, (g, komut) in enumerate(secim):
        for i, k in enumerate(["en", "tr"]):
            ax[i, j].imshow(son_kare(g, k)); ax[i, j].set(xticks=[], yticks=[])
            for c in ax[i, j].spines.values():
                c.set(color=ACIK, lw=.6)
        ax[0, j].set_title(f"Görev {g}: {komut}", fontsize=7.5, color=KOYU, linespacing=1.15)
    ax[0, 0].set_ylabel("İngilizce komut", fontsize=8, color=KOYU); ax[1, 0].set_ylabel("Türkçe komut", fontsize=8, color=KOYU)
    fig.subplots_adjust(wspace=.03, hspace=.03, left=.04, right=.995, top=.9, bottom=.005)
    kaydet(fig, "sekil2_kareler")


def kaydet(fig, ad):
    CIKTI.mkdir(parents=True, exist_ok=True)
    fig.savefig(CIKTI / f"{ad}.png", dpi=300, bbox_inches="tight", pad_inches=.03, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    plt.rcParams["font.family"] = ["Arial", "DejaVu Sans"]
    ana = istatistik()
    sekil_akis(); sekil_kareler(); sekil_diller(ana)
    print(f"\nŞekiller: {CIKTI}")
