import math

from asal import TABANLAR, asal_mi, carpanlara_ayir, deneme_bolmesi, miller_rabin_tanigi, yontem
from bicim import ondalik, sayi, ust_yaz
from germain import zincir

EN_BUYUK = 10**24


def _carpan_yazisi(carpanlar, cozulemeyen):
    toplam_us = sum(us for _, us in carpanlar)
    if toplam_us <= 4:
        parcalar = [sayi(p) for p, us in carpanlar for _ in range(us)]
    else:
        parcalar = [sayi(p) if us == 1 else sayi(p) + ust_yaz(us) for p, us in carpanlar]
    parcalar += [f"{sayi(u)} (bileşik)" for u in cozulemeyen]
    return " × ".join(parcalar)


def _asal_nedeni(n):
    if yontem(n) == "miller-rabin":
        return (
            f"Deterministik Miller–Rabin testi {len(TABANLAR)} asal tabanla (2, 3, 5, …, 41) uygulandı, hiçbir taban bileşiklik tanığı çıkmadı. "
            "n < 3,317·10²⁴ için bu test kesin sonuç verir."
        )
    kok = math.sqrt(n)
    if kok < 2:
        return f"√{sayi(n)} ≈ {ondalik(kok)} < 2 olduğundan denenecek bölen yok; 1 ve kendisinden başka böleni bulunmaz."
    if kok <= 30:
        kucukler = [k for k in range(2, int(kok) + 1) if deneme_bolmesi(k)]
        return f"√{sayi(n)} ≈ {ondalik(kok)}. Bu değere kadar olan asallar ({', '.join(map(str, kucukler))}) {sayi(n)} sayısını tam bölmüyor; 1 ve kendisinden başka böleni yok."
    return f"√{sayi(n)} ≈ {ondalik(kok)} değerine kadar yapılan deneme bölmesinde bölen bulunmadı; 1 ve kendisinden başka böleni yok."


def asallik(n):
    if n < 0:
        return {"asal": False, "denklem": None, "carpanlar": [], "neden": "Negatif sayılar asal değildir; asal sayılar 1’den büyük doğal sayılardır."}
    if n == 0:
        return {"asal": False, "denklem": None, "carpanlar": [], "neden": "0 asal değildir; asal sayılar 1’den büyük doğal sayılardır (0 her pozitif tam sayıya bölünür)."}
    if n == 1:
        return {"asal": False, "denklem": None, "carpanlar": [], "neden": "1 asal değildir; asal sayının tam olarak iki pozitif böleni olmalı, 1’in ise tek böleni var."}
    if asal_mi(n):
        return {"asal": True, "denklem": None, "carpanlar": [], "neden": _asal_nedeni(n)}

    carpanlar, cozulemeyen = carpanlara_ayir(n)
    neden = f"En küçük asal bölen: {sayi(carpanlar[0][0])}." if carpanlar else ""
    if cozulemeyen:
        tanik = miller_rabin_tanigi(cozulemeyen[0])
        neden += f" Kalan çarpan ayrılamadı ama a = {tanik} tabanı Miller–Rabin bileşiklik tanığı, yani kesinlikle bileşik."
    denklem = f"{sayi(n)} = {_carpan_yazisi(carpanlar, cozulemeyen)}" if carpanlar or cozulemeyen else None
    return {"asal": False, "denklem": denklem, "carpanlar": carpanlar, "neden": neden.strip()}


def _bolunme_notu(p, q, q_bilgi):
    if not q_bilgi["carpanlar"]:
        return None
    r = q_bilgi["carpanlar"][0][0]
    if r == q:
        return None
    k = p % r
    return (
        f"{sayi(p)} ≡ {sayi(k)} (mod {sayi(r)}) olduğundan 2p + 1 ≡ 2·{sayi(k)} + 1 = {sayi(2 * k + 1)} ≡ 0 (mod {sayi(r)}), "
        f"yani 2p + 1 sayısı {sayi(r)} ile tam bölünüyor. Genel kural: p ≡ (r − 1)/2 (mod r) ise r, 2p + 1’i böler."
    )


def incele(p):
    q = 2 * p + 1
    p_bilgi = asallik(p)
    q_bilgi = asallik(q)
    germain = p_bilgi["asal"] and q_bilgi["asal"]
    yaz_p = f"({sayi(p)})" if p < 0 else sayi(p)

    adimlar = [
        ("bilgi", f"Girdi geçerli bir tam sayı: p = {sayi(p)}.", None, None),
        ("evet" if p_bilgi["asal"] else "hayir", f"{sayi(p)} asal sayı{'dır' if p_bilgi['asal'] else ' değildir'}.", p_bilgi["denklem"], p_bilgi["neden"]),
        ("bilgi", "q = 2p + 1 hesaplanır.", f"2 × {yaz_p} + 1 = {sayi(q)}", None),
        ("evet" if q_bilgi["asal"] else "hayir", f"{sayi(q)} asal sayı{'dır' if q_bilgi['asal'] else ' değildir'}.", q_bilgi["denklem"], q_bilgi["neden"]),
    ]
    if p_bilgi["asal"] and not q_bilgi["asal"]:
        not_ = _bolunme_notu(p, q, q_bilgi)
        if not_:
            adimlar.append(("bilgi", "Neden bölünüyor?", None, not_))

    if germain:
        adimlar.append(("evet", "İki koşul da sağlanıyor.", "Asal(p) ∧ Asal(2p + 1) = doğru", None))
    elif p_bilgi["asal"]:
        adimlar.append(("hayir", "İkinci koşul sağlanmıyor.", None, f"p asal ama 2p + 1 = {sayi(q)} asal değil."))
    elif q_bilgi["asal"]:
        adimlar.append(("hayir", f"{sayi(q)} asal olmasına rağmen {sayi(p)} asal değil.", None, "Birinci koşul (p asal) sağlanmıyor. Sadece 2p + 1’in asal olması yetmez."))
    else:
        adimlar.append(("hayir", "İki koşul da sağlanmıyor.", None, f"Ne p ne de 2p + 1 = {sayi(q)} asal."))

    uyeler = []
    if germain:
        uyeler = zincir(p)
        adimlar.append(("bilgi", f"q = {sayi(q)} bir güvenli asal (safe prime).", None, f"Güvenli asal: q ve (q − 1)/2 = {sayi(p)} ikisi de asal. p Germain asalı, q güvenli asal."))
        sonraki = 2 * uyeler[-1] + 1
        adimlar.append(
            (
                "bilgi",
                f"Cunningham zinciri (1. tür) uzunluğu: {len(uyeler)}.",
                " → ".join(map(sayi, uyeler)),
                f"Zincir burada bitiyor: 2 × {sayi(uyeler[-1])} + 1 = {sayi(sonraki)} asal değil.",
            )
        )

    sonuc = f"Sonuç: {sayi(p)} Sophie Germain asalı{'dır' if germain else ' değildir'}."
    return {"p": p, "q": q, "germain": germain, "adimlar": adimlar, "sonuc": sonuc, "zincir": uyeler}


def girdi_oku(metin):
    temiz = metin.strip().replace(" ", "").replace(".", "")
    if not temiz:
        return None, "Bir tam sayı girin."
    if not temiz.lstrip("-").isdigit():
        return None, "Yalnızca tam sayı girilebilir (ör. 11, -5, 1 000 003)."
    n = int(temiz)
    if abs(n) > EN_BUYUK:
        return None, "Sayı en fazla 10²⁴ olabilir."
    return n, None


def analiz_metni(a):
    satirlar = [f"Germain Lab — Sayı analizi: p = {sayi(a['p'])}", ""]
    for i, (_, baslik, formul, aciklama) in enumerate(a["adimlar"], start=1):
        satirlar.append(f"{i}. {baslik}")
        if formul:
            satirlar.append(f"   {formul}")
        if aciklama:
            satirlar.append(f"   {aciklama}")
    satirlar += ["", a["sonuc"]]
    return "\n".join(satirlar)
