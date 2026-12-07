import math
import time
from itertools import compress

from asal import asal_mi, deneme_bolmesi, kalbur

ALGORITMALAR = {
    "kalbur": "Eratosthenes kalburu",
    "segmentli": "Segmentli kalbur",
    "deneme": "Deneme bölmesi",
}


def germain_mi(p):
    return asal_mi(p) and asal_mi(2 * p + 1)


def kalburla(n):
    isaret = kalbur(2 * n + 1)
    asallar = list(compress(range(n + 1), isaret[: n + 1]))
    germainler = [p for p in asallar if isaret[2 * p + 1]]
    return asallar, germainler, isaret


def denemeyle(n):
    return [p for p in range(2, n + 1) if deneme_bolmesi(p) and deneme_bolmesi(2 * p + 1)]


def _segment(a, b, kucuk_asallar):
    isaret = bytearray([1]) * (b - a + 1)
    for p in kucuk_asallar:
        if p * p > b:
            break
        bas = max(p * p, (a + p - 1) // p * p)
        isaret[bas - a :: p] = bytes(len(range(bas - a, b - a + 1, p)))
    return isaret


def segmentli(n, boy=1 << 15):
    if n < 2:
        return []
    kok = math.isqrt(2 * n + 1)
    kucukler = list(compress(range(kok + 1), kalbur(kok)))
    sonuc = []
    for bas in range(2, n + 1, boy):
        son = min(bas + boy - 1, n)
        p_seg = _segment(bas, son, kucukler)
        q_seg = _segment(2 * bas + 1, 2 * son + 1, kucukler)
        for i in compress(range(son - bas + 1), p_seg):
            if q_seg[2 * i]:
                sonuc.append(bas + i)
    return sonuc


def zincir(p, en_fazla=20):
    uyeler = []
    while len(uyeler) < en_fazla and asal_mi(p):
        uyeler.append(p)
        p = 2 * p + 1
    return uyeler


class VeriKumesi:
    def __init__(self, n, algoritma="kalbur"):
        self.n = n
        self.algoritma = algoritma
        bas = time.perf_counter()
        if algoritma == "kalbur":
            self.asallar, self.germainler, self.isaret = kalburla(n)
            self.sure = time.perf_counter() - bas
        else:
            self.germainler = segmentli(n) if algoritma == "segmentli" else denemeyle(n)
            self.sure = time.perf_counter() - bas
            self.asallar, _, self.isaret = kalburla(n)
        self.germain_kume = set(self.germainler)
        self.zincirler = {p: self._zincir_uzunlugu(p) for p in self.germainler}

    def asal_mi(self, x):
        if 0 <= x < len(self.isaret):
            return bool(self.isaret[x])
        return asal_mi(x)

    def _zincir_uzunlugu(self, p):
        uzunluk = 0
        while uzunluk < 20 and self.asal_mi(p):
            uzunluk += 1
            p = 2 * p + 1
        return uzunluk
