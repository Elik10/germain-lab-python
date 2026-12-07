import math

from bicim import ondalik, sayi

MAVI = "#3987e5"
TURUNCU = "#d95926"
YESIL = "#199e70"
IZGARA = "#e6e6e6"
EKSEN = "#888888"
YAZI = "#444444"


def yuvarlak_ust(x):
    if x <= 0:
        return 1
    taban = 10 ** math.floor(math.log10(x))
    for k in (1, 2, 2.5, 5, 10):
        if x <= k * taban:
            return k * taban
    return 10 * taban


def kisa(x):
    if abs(x) >= 1_000_000:
        return ondalik(x / 1_000_000, 1).rstrip("0").rstrip(",") + " Mn"
    if x == int(x):
        return sayi(int(x))
    return ondalik(x, 2)


def _alan(tuval, sol=88, sag=24, ust=44, alt=56):
    w = max(tuval.winfo_width(), 200)
    h = max(tuval.winfo_height(), 160)
    return sol, ust, w - sag, h - alt


def _gosterge(tuval, seriler, x, y):
    bas = x
    for ad, renk in seriler:
        yazi = tuval.create_text(x + 18, y, text=ad, anchor="w", fill=YAZI, font=("Segoe UI", 9))
        if tuval.bbox(yazi)[2] > tuval.winfo_width() - 10 and x > bas:
            x, y = bas, y + 16
            tuval.coords(yazi, x + 18, y)
        tuval.create_rectangle(x, y - 5, x + 12, y + 5, fill=renk, outline=renk)
        x = tuval.bbox(yazi)[2] + 18


def _y_ekseni(tuval, x0, y0, x1, y1, ust_deger, bicim=kisa, adet=5):
    for i in range(adet + 1):
        y = y1 - (y1 - y0) * i / adet
        tuval.create_line(x0, y, x1, y, fill=IZGARA)
        tuval.create_text(x0 - 8, y, text=bicim(ust_deger * i / adet), anchor="e", fill=YAZI, font=("Segoe UI", 9))
    tuval.create_line(x0, y1, x1, y1, fill=EKSEN)


def cubuk_grafik(tuval, etiketler, seriler, x_baslik="", y_baslik="", degerleri_yaz=False):
    tuval.delete("all")
    x0, y0, x1, y1 = _alan(tuval)
    en_buyuk = max([max(d, default=0) for _, _, d in seriler], default=0)
    ust = yuvarlak_ust(en_buyuk)
    _y_ekseni(tuval, x0, y0, x1, y1, ust)
    _gosterge(tuval, [(ad, renk) for ad, renk, _ in seriler], x0, 16)

    adet = max(len(etiketler), 1)
    bant = (x1 - x0) / adet
    cubuk = max(1, min(40, bant * 0.8 / len(seriler)))
    etiket_aralik = max(1, math.ceil(adet / max(1, (x1 - x0) // 70)))
    for i, etiket in enumerate(etiketler):
        sol = x0 + i * bant + (bant - cubuk * len(seriler)) / 2
        for j, (_, renk, degerler) in enumerate(seriler):
            deger = degerler[i]
            if deger <= 0:
                continue
            yuk = (y1 - y0) * deger / ust
            tuval.create_rectangle(sol + j * cubuk, y1 - yuk, sol + (j + 1) * cubuk - 1, y1, fill=renk, outline="")
            if degerleri_yaz:
                tuval.create_text(sol + (j + 0.5) * cubuk, y1 - yuk - 8, text=sayi(deger), fill=YAZI, font=("Segoe UI", 8))
        if i % etiket_aralik == 0:
            tuval.create_text(x0 + (i + 0.5) * bant, y1 + 14, text=etiket, fill=YAZI, font=("Segoe UI", 9))
    tuval.create_text((x0 + x1) / 2, y1 + 38, text=x_baslik, fill=YAZI, font=("Segoe UI", 9, "bold"))
    tuval.create_text(14, (y0 + y1) / 2, text=y_baslik, angle=90, fill=YAZI, font=("Segoe UI", 9, "bold"))


def cizgi_grafik(tuval, seriler, x_baslik="", y_baslik="", y_bicim=kisa, log=False):
    tuval.delete("all")
    x0, y0, x1, y1 = _alan(tuval)
    noktalar = [n for _, _, ns in seriler for n in ns]
    if not noktalar:
        return
    donustur = (lambda v: math.log10(v)) if log else (lambda v: v)
    xs = [donustur(x) for x, _ in noktalar]
    ys = [donustur(y) for _, y in noktalar if y > 0 or not log]
    x_min, x_max = min(xs), max(xs)
    if log:
        y_min, y_max = math.floor(min(ys)), math.ceil(max(ys))
    else:
        y_min, y_max = 0, yuvarlak_ust(max(ys))
    if x_max == x_min:
        x_max += 1
    if y_max == y_min:
        y_max += 1

    px = lambda v: x0 + (x1 - x0) * (donustur(v) - x_min) / (x_max - x_min)
    py = lambda v: y1 - (y1 - y0) * (donustur(v) - y_min) / (y_max - y_min)

    if log:
        for k in range(int(y_min), int(y_max) + 1):
            y = py(10**k)
            tuval.create_line(x0, y, x1, y, fill=IZGARA)
            tuval.create_text(x0 - 8, y, text=y_bicim(10**k), anchor="e", fill=YAZI, font=("Segoe UI", 9))
        for k in range(math.ceil(x_min), math.floor(x_max) + 1):
            tuval.create_text(px(10**k), y1 + 14, text="10" + "⁰¹²³⁴⁵⁶⁷⁸⁹"[k] if k < 10 else f"1e{k}", fill=YAZI, font=("Segoe UI", 9))
        tuval.create_line(x0, y1, x1, y1, fill=EKSEN)
    else:
        _y_ekseni(tuval, x0, y0, x1, y1, y_max, y_bicim)
        for i in range(6):
            deger = x_min + (x_max - x_min) * i / 5
            tuval.create_text(px(deger), y1 + 14, text=kisa(round(deger)), fill=YAZI, font=("Segoe UI", 9))

    _gosterge(tuval, [(ad, renk) for ad, renk, _ in seriler], x0, 16)
    for _, renk, ns in seriler:
        ns = [(x, y) for x, y in ns if y > 0 or not log]
        if len(ns) > 1:
            tuval.create_line(*[c for x, y in ns for c in (px(x), py(y))], fill=renk, width=2)
        if len(ns) <= 30:
            for x, y in ns:
                tuval.create_oval(px(x) - 3, py(y) - 3, px(x) + 3, py(y) + 3, fill=renk, outline=renk)
    tuval.create_text((x0 + x1) / 2, y1 + 38, text=x_baslik, fill=YAZI, font=("Segoe UI", 9, "bold"))
    tuval.create_text(14, (y0 + y1) / 2, text=y_baslik, angle=90, fill=YAZI, font=("Segoe UI", 9, "bold"))
