import re

from germain import kalburla

HARFLER = list("ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ")

_germainler = []


def ilk_germainler(adet):
    global _germainler
    sinir = 64
    while len(_germainler) < adet:
        _germainler = kalburla(sinir)[1]
        sinir *= 2
    return _germainler[:adet]


def tablo(mod=91):
    if not isinstance(mod, int) or mod < 2:
        raise ValueError(f"Geçersiz modül: {mod}")
    satirlar = []
    for sira, (harf, p) in enumerate(zip(HARFLER, ilk_germainler(len(HARFLER))), start=1):
        iki_kat = 2 * p
        q = iki_kat + 1
        toplam = q + p
        bolum = toplam // mod
        satirlar.append({"sira": sira, "harf": harf, "p": p, "iki_kat": iki_kat, "q": q, "toplam": toplam, "bolum": bolum, "kod": toplam - bolum * mod})
    return satirlar


def kod_yaz(kod, mod=91):
    return str(kod).zfill(len(str(mod - 1)))


def turkce_buyut(metin):
    return metin.replace("i", "İ").replace("ı", "I").upper()


def koda_gore(mod):
    kodlar = {}
    for s in tablo(mod):
        kodlar.setdefault(s["kod"], []).append(s["harf"])
    return kodlar


def modul_incele(mod):
    kodlar = koda_gore(mod)
    cakismalar = sorted((kod, h) for kod, h in kodlar.items() if len(h) > 1)
    return {"mod": mod, "farkli": len(kodlar), "cakismalar": cakismalar, "cozulebilir": len(kodlar) == len(HARFLER)}


def modul_tara(bas, son):
    return [modul_incele(m) for m in range(bas, son + 1)]


def sonraki_cakismasiz(mod, sinir=10_000):
    for m in range(mod + 1, sinir + 1):
        if modul_incele(m)["cozulebilir"]:
            return m
    return None


def sifrele(metin, mod=91):
    kodlar = {s["harf"]: s["kod"] for s in tablo(mod)}
    kelimeler = []
    bilinmeyen = []
    for kelime in turkce_buyut(metin).split():
        parca = []
        for harf in kelime:
            if harf in kodlar:
                parca.append(kod_yaz(kodlar[harf], mod))
            elif harf not in bilinmeyen:
                bilinmeyen.append(harf)
        if parca:
            kelimeler.append("-".join(parca))
    return " / ".join(kelimeler), bilinmeyen


def coz(girdi, mod=91):
    genislik = len(str(mod - 1))
    kodlar = koda_gore(mod)
    sorunlar = []
    kelimeler = []
    for parca in girdi.split("/"):
        for karakter in dict.fromkeys(re.findall(r"[^\d\s\-.,;]", parca)):
            sorunlar.append(f"“{karakter}” karakteri yok sayıldı.")
        kelime = ""
        for grup in re.findall(r"\d+", parca):
            grup = grup.zfill(genislik)
            if len(grup) % genislik:
                sorunlar.append(f"“{grup}” iki basamaklı kodlara bölünemiyor.")
                kelime += "?"
                continue
            for i in range(0, len(grup), genislik):
                kod = grup[i : i + genislik]
                harfler = kodlar.get(int(kod))
                if not harfler:
                    sorunlar.append(f"{kod} kodu tabloda yok.")
                elif len(harfler) > 1:
                    sorunlar.append(f"{kod} kodu birden fazla harfe ait: {', '.join(harfler)}.")
                kelime += harfler[0] if harfler and len(harfler) == 1 else "?"
        if kelime:
            kelimeler.append(kelime)
    return " ".join(kelimeler), sorunlar
