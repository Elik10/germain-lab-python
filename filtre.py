def aralik(alt=None, ust=None):
    return lambda p, veri: (alt is None or p >= alt) and (ust is None or p <= ust)


def basamak(adet):
    return lambda p, veri: len(str(p)) == adet


def son_basamak(rakamlar):
    rakamlar = set(rakamlar)
    return lambda p, veri: p % 10 in rakamlar


def mod(m, kalan):
    return lambda p, veri: p % m == kalan % m


def q_asal(asal=True):
    return lambda p, veri: veri.asal_mi(2 * p + 1) == asal


def zincir_en_az(uzunluk):
    return lambda p, veri: veri.zincirler.get(p, 0) >= uzunluk


def filtrele(veri, kosullar, evren="germain", baglac="ve", azalan=False):
    sayilar = veri.germainler if evren == "germain" else veri.asallar
    if kosullar:
        birles = all if baglac == "ve" else any
        sayilar = [p for p in sayilar if birles(k(p, veri) for k in kosullar)]
    return sorted(sayilar, reverse=True) if azalan else list(sayilar)
