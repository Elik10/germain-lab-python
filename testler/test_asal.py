import random
import unittest

from asal import asal_mi, carpanlara_ayir, deneme_bolmesi, kalbur


class AsalTestleri(unittest.TestCase):
    def test_kucuk_sayilar(self):
        self.assertEqual([n for n in range(30) if asal_mi(n)], [2, 3, 5, 7, 11, 13, 17, 19, 23, 29])
        self.assertFalse(asal_mi(-7))
        self.assertFalse(asal_mi(1))

    def test_kalburdaki_asal_sayilari(self):
        isaret = kalbur(10**6)
        for n, beklenen in [(10, 4), (100, 25), (1000, 168), (10**4, 1229), (10**5, 9592), (10**6, 78498)]:
            self.assertEqual(sum(isaret[: n + 1]), beklenen)

    def test_kalbur_deneme_bolmesiyle_ayni(self):
        isaret = kalbur(20_000)
        self.assertEqual([n for n in range(20_001) if isaret[n]], [n for n in range(20_001) if deneme_bolmesi(n)])

    def test_miller_rabin_buyuk_sayilar(self):
        self.assertTrue(asal_mi(2**61 - 1))
        self.assertTrue(asal_mi(10**18 + 9))
        self.assertFalse(asal_mi(3_215_031_751))
        self.assertFalse(asal_mi(3_825_123_056_546_413_051))
        self.assertFalse(asal_mi(561 * 1_000_003))

    def test_miller_rabin_deneme_bolmesiyle_ayni(self):
        rastgele = random.Random(7)
        for _ in range(300):
            n = rastgele.randrange(10**6, 10**9)
            self.assertEqual(asal_mi(n), deneme_bolmesi(n), n)

    def test_carpanlara_ayirma(self):
        self.assertEqual(carpanlara_ayir(5759), ([(13, 1), (443, 1)], []))
        self.assertEqual(carpanlara_ayir(10**24), ([(2, 24), (5, 24)], []))
        carpanlar, kalan = carpanlara_ayir(1_000_003 * 999_983 * 7)
        self.assertEqual(carpanlar, [(7, 1), (999_983, 1), (1_000_003, 1)])
        self.assertEqual(kalan, [])


if __name__ == "__main__":
    unittest.main()
