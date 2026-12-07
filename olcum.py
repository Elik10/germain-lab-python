import platform
import statistics
import time
from datetime import datetime

from bicim import ondalik, sayi
from germain import ALGORITMALAR, denemeyle, kalburla, segmentli

CALISTIR = {
    "deneme": denemeyle,
    "kalbur": lambda n: kalburla(n)[1],
    "segmentli": segmentli,
}
BOYUTLAR = [100, 1_000, 10_000, 100_000, 1_000_000]
DENEME_SINIRI = 1_000_000


def olc(boyutlar, algoritmalar, tekrar=5, isinma=1, ilerleme=None, iptal=None):
    olcumler = []
    toplam = len(boyutlar) * len(algoritmalar)
    bitti = 0
    bas = time.perf_counter()
    for n in boyutlar:
        sonuclar = {}
        for ad in algoritmalar:
            if iptal and iptal.is_set():
                return None
            if ilerleme:
                ilerleme(bitti, toplam, f"{ALGORITMALAR[ad]}, N = {sayi(n)}")
            if ad == "deneme" and n > DENEME_SINIRI:
                olcumler.append({"algoritma": ad, "n": n, "durum": "atlandı"})
                bitti += 1
                continue
            for _ in range(isinma):
                CALISTIR[ad](n)
            sureler = []
            for _ in range(tekrar):
                t = time.perf_counter()
                liste = CALISTIR[ad](n)
                sureler.append(time.perf_counter() - t)
            sonuclar[ad] = liste
            olcumler.append({
                "algoritma": ad,
                "n": n,
                "durum": "tamam",
                "medyan": statistics.median(sureler),
                "en_az": min(sureler),
                "en_cok": max(sureler),
                "germain": len(liste),
            })
            bitti += 1
        ayni = len({tuple(l) for l in sonuclar.values()}) <= 1
        for o in olcumler:
            if o["n"] == n and o["durum"] == "tamam":
                o["dogru"] = ayni
    return {
        "olcumler": olcumler,
        "tarih": datetime.now(),
        "toplam_sure": time.perf_counter() - bas,
        "ortam": f"Python {platform.python_version()} · {platform.system()} {platform.release()} · {platform.machine()}",
        "tekrar": tekrar,
    }


H1_IFADE = "Toplu Germain asalı üretiminde, yeterince büyük aralıklarda kalbur algoritması tekrarlanan deneme bölmesinden daha hızlıdır."


def h1(rapor):
    if not rapor:
        return "yetersiz", "Henüz ölçüm yapılmadı. Performans sekmesinden bir ölçüm çalıştırın."
    olcum = {(o["algoritma"], o["n"]): o for o in rapor["olcumler"] if o["durum"] == "tamam"}
    karsilastirma = []
    for n in sorted({o["n"] for o in rapor["olcumler"]}):
        d, k = olcum.get(("deneme", n)), olcum.get(("kalbur", n))
        if not d or not k:
            continue
        oran = d["medyan"] / k["medyan"]
        hizli = "berabere" if abs(oran - 1) < 0.05 else ("kalbur" if oran > 1 else "deneme")
        ayrik = d["en_az"] > k["en_cok"] or k["en_az"] > d["en_cok"]
        karsilastirma.append((n, oran, hizli, ayrik))
    if len(karsilastirma) < 2:
        return "yetersiz", "Hipotezi sınamak için deneme bölmesi ve kalbur en az iki farklı N değerinde ölçülmeli."

    esik = None
    for n, _, hizli, _ in reversed(karsilastirma):
        if hizli != "kalbur":
            break
        esik = n
    son_n, son_oran, son_hizli, _ = karsilastirma[-1]
    ayrik_sayisi = sum(1 for *_, ayrik in karsilastirma if ayrik)
    ek = f" {len(karsilastirma)} karşılaştırmanın {ayrik_sayisi} tanesinde iki algoritmanın bütün ölçümleri birbirinden ayrık."
    if son_hizli == "kalbur":
        return "desteklendi", (
            f"N ≥ {sayi(esik)} için kalbur daha hızlı; en büyük ortak N = {sayi(son_n)} değerinde "
            f"deneme bölmesi {ondalik(son_oran, 1)} kat daha uzun sürdü." + ek
        )
    return "desteklenmedi", f"En büyük ortak N = {sayi(son_n)} değerinde kalbur daha hızlı değil." + ek
