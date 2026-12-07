import csv
import json
from datetime import datetime

from germain import ALGORITMALAR


def germain_csv(veri, yol):
    with open(yol, "w", newline="", encoding="utf-8-sig") as f:
        yazici = csv.writer(f, delimiter=";")
        yazici.writerow(["sira", "p", "q = 2p + 1", "zincir_uzunlugu"])
        for i, p in enumerate(veri.germainler, start=1):
            yazici.writerow([i, p, 2 * p + 1, veri.zincirler[p]])


def asal_csv(veri, yol):
    with open(yol, "w", newline="", encoding="utf-8-sig") as f:
        yazici = csv.writer(f, delimiter=";")
        yazici.writerow(["sira", "p", "germain_mi"])
        for i, p in enumerate(veri.asallar, start=1):
            yazici.writerow([i, p, "evet" if p in veri.germain_kume else "hayir"])


def sayi_listesi_csv(sayilar, veri, yol):
    with open(yol, "w", newline="", encoding="utf-8-sig") as f:
        yazici = csv.writer(f, delimiter=";")
        yazici.writerow(["p", "q = 2p + 1", "q_asal_mi", "zincir_uzunlugu"])
        for p in sayilar:
            yazici.writerow([p, 2 * p + 1, "evet" if veri.asal_mi(2 * p + 1) else "hayir", veri.zincirler.get(p, 0)])


def veri_json(veri, yol):
    icerik = {
        "uygulama": "Germain Lab (Python)",
        "olusturulma": datetime.now().isoformat(timespec="seconds"),
        "n": veri.n,
        "algoritma": ALGORITMALAR[veri.algoritma],
        "sure_saniye": round(veri.sure, 6),
        "asal_sayisi": len(veri.asallar),
        "germain_sayisi": len(veri.germainler),
        "germainler": veri.germainler,
    }
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(icerik, f, ensure_ascii=False)
