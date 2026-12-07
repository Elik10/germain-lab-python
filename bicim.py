def sayi(n):
    return f"{n:,}".replace(",", ".")


def ondalik(x, basamak=2):
    return f"{x:,.{basamak}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def yuzde(oran, basamak=1):
    return "%" + ondalik(oran * 100, basamak)


def sure(saniye):
    ms = saniye * 1000
    if ms < 1:
        return f"{ondalik(ms * 1000, 1)} µs"
    if ms < 1000:
        return f"{ondalik(ms, 1)} ms"
    return f"{ondalik(saniye, 2)} s"


def ust_yaz(n):
    return str(n).translate(str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻"))
