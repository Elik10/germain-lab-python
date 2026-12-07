import math
from bisect import bisect_right
from collections import Counter

from bicim import sayi, yuzde

C2 = 0.6601618158468696


def hl_basit(n):
    if n < 2:
        return 0.0
    return 2 * C2 * n / math.log(n) ** 2


def hl_integral(n, parca=4000):
    if n <= 2:
        return 0.0
    a, b = math.log(2), math.log(n)
    h = (b - a) / parca
    f = lambda t: math.exp(t) / (t * (t + math.log(2)))
    toplam = f(a) + f(b) + sum(f(a + i * h) * (2 if i % 2 == 0 else 4) for i in range(1, parca))
    return 2 * C2 * h / 3 * toplam


def kac_tane(sirali, ust):
    return bisect_right(sirali, ust)


def aralikta(sirali, alt, ust):
    return 0 if ust < alt else bisect_right(sirali, ust) - bisect_right(sirali, alt - 1)


def ozet(veri):
    a, g = len(veri.asallar), len(veri.germainler)
    return {"asal": a, "germain": g, "oran": g / a if a else None}


def gruplar(veri, bas, son, genislik):
    sonuc = []
    for alt in range(bas, son + 1, genislik):
        ust = min(alt + genislik - 1, son)
        a = aralikta(veri.asallar, alt, ust)
        g = aralikta(veri.germainler, alt, ust)
        sonuc.append({"alt": alt, "ust": ust, "asal": a, "germain": g, "oran": g / a if a else None})
    return sonuc


def kumulatif(veri, bas, son, nokta=300):
    adim = min(nokta, son - bas + 1)
    xs = [son] if adim == 1 else [round(bas + (son - bas) * i / (adim - 1)) for i in range(adim)]
    return [(x, kac_tane(veri.germainler, x)) for x in xs]


def farklar(germainler):
    return Counter(b - a for a, b in zip(germainler, germainler[1:]))


def son_basamaklar(germainler):
    sayac = Counter(p % 10 for p in germainler)
    return [sayac.get(d, 0) for d in range(10)]


def esikler(veri):
    noktalar = []
    n = 10
    while n <= veri.n:
        noktalar.append(n)
        n *= 10
    if not noktalar or noktalar[-1] != veri.n:
        noktalar.append(veri.n)
    sonuc = []
    for n in noktalar:
        a = kac_tane(veri.asallar, n)
        g = kac_tane(veri.germainler, n)
        sonuc.append({"n": n, "asal": a, "germain": g, "oran": g / a if a else None, "integral": hl_integral(n), "basit": hl_basit(n)})
    return sonuc


def _onun_kuvveti_mi(n):
    return n >= 10 and str(n).rstrip("0") == "1"


def goreli_hata(tahmin, gozlenen):
    return (tahmin - gozlenen) / gozlenen


H2_IFADE = "N = 10, 100, 1 000, … için Germain asallarının asal sayılar içindeki gözlenen oranı N büyüdükçe azalır."
H3_IFADE = "N ≥ 100 için basit biçim 2C₂N/(ln N)² gözlenen Germain sayısını küçük tahmin eder, integral biçim 2C₂∫dt/(ln t · ln 2t) her noktada gözleme daha yakındır."


def h2(veri):
    satirlar = [e for e in esikler(veri) if _onun_kuvveti_mi(e["n"]) and e["oran"] is not None]
    if len(satirlar) < 3:
        return "yetersiz", "En az üç ölçüm noktası (N ≥ 1 000) gerekiyor. Ana Panel’den N’yi artırın."
    artislar = sum(1 for onceki, e in zip(satirlar, satirlar[1:]) if e["oran"] >= onceki["oran"])
    seri = " · ".join(f"{sayi(e['n'])}: {yuzde(e['oran'], 2)}" for e in satirlar)
    if artislar == 0:
        return "desteklendi", f"Ardışık bütün noktalarda oran azaldı ({seri})."
    return "desteklenmedi", f"{artislar} noktada oran azalmadı ({seri})."


def h3(veri):
    satirlar = [e for e in esikler(veri) if _onun_kuvveti_mi(e["n"]) and e["n"] >= 100]
    if len(satirlar) < 2:
        return "yetersiz", "En az iki ölçüm noktası (N ≥ 1 000) gerekiyor."
    tutmayan = 0
    for e in satirlar:
        basit = goreli_hata(e["basit"], e["germain"])
        integral = goreli_hata(e["integral"], e["germain"])
        if not (basit < 0 and abs(integral) < abs(basit)):
            tutmayan += 1
    son = satirlar[-1]
    kuyruk = (
        f"N = {sayi(son['n'])}: gözlenen {sayi(son['germain'])}, integral {sayi(round(son['integral']))} "
        f"({yuzde(goreli_hata(son['integral'], son['germain']), 2)}), basit {sayi(round(son['basit']))} "
        f"({yuzde(goreli_hata(son['basit'], son['germain']), 2)})."
    )
    if tutmayan == 0:
        return "desteklendi", f"{len(satirlar)} noktanın hepsinde geçerli. {kuyruk}"
    return "desteklenmedi", f"{tutmayan} noktada geçerli değil. {kuyruk}"


def bilinen_sonuclar(veri):
    g = veri.germainler
    buyukler = lambda alt: sum(1 for p in g if p > alt)
    return [
        (
            "p > 3 olan her Germain asalı için p ≡ 5 (mod 6).",
            buyukler(3),
            sum(1 for p in g if p > 3 and p % 6 != 5),
        ),
        (
            "p > 5 olan hiçbir Germain asalının son basamağı 7 değildir.",
            buyukler(5),
            sum(1 for p in g if p > 5 and p % 10 == 7),
        ),
        (
            "p > 3 için ardışık Germain asalları arasındaki fark 6’nın katıdır.",
            max(0, buyukler(3) - 1),
            sum(1 for i in range(3, len(g)) if (g[i] - g[i - 1]) % 6),
        ),
    ]
