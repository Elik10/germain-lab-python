import math

TABANLAR = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
DENEME_SINIRI = 1_000_000


def kalbur(n):
    if n < 2:
        return bytearray(max(n + 1, 0))
    isaret = bytearray([1]) * (n + 1)
    isaret[0] = isaret[1] = 0
    for i in range(2, math.isqrt(n) + 1):
        if isaret[i]:
            isaret[i * i :: i] = bytes(len(range(i * i, n + 1, i)))
    return isaret


def deneme_bolmesi(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    for d in range(3, math.isqrt(n) + 1, 2):
        if n % d == 0:
            return False
    return True


def miller_rabin_tanigi(n):
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in TABANLAR:
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return a
    return None


def asal_mi(n):
    if n < 2:
        return False
    if n < DENEME_SINIRI:
        return deneme_bolmesi(n)
    for p in TABANLAR:
        if n % p == 0:
            return False
    return miller_rabin_tanigi(n) is None


def yontem(n):
    if n < 2:
        return "tanım"
    return "deneme bölmesi" if n < DENEME_SINIRI else "miller-rabin"


def _rho(n, adim_siniri=300_000):
    if n % 2 == 0:
        return 2
    for c in range(1, 20):
        x = y = 2
        d = 1
        adim = 0
        while d == 1 and adim < adim_siniri:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = math.gcd(abs(x - y), n)
            adim += 1
        if 1 < d < n:
            return d
    return None


def carpanlara_ayir(n):
    carpanlar = {}
    cozulemeyen = []
    d = 2
    while d * d <= n and d <= 100_000:
        while n % d == 0:
            carpanlar[d] = carpanlar.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    yigin = [n] if n > 1 else []
    while yigin:
        m = yigin.pop()
        if asal_mi(m):
            carpanlar[m] = carpanlar.get(m, 0) + 1
            continue
        bolen = _rho(m)
        if bolen is None:
            cozulemeyen.append(m)
        else:
            yigin += [bolen, m // bolen]
    return sorted(carpanlar.items()), cozulemeyen
