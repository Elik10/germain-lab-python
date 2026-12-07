import unittest

import filtre
import istatistik
from analiz import girdi_oku, incele
from germain import VeriKumesi

VERI = VeriKumesi(10**6)


def basliklar(n):
    return [a[1] for a in incele(n)["adimlar"]]


class AnalizTestleri(unittest.TestCase):
    def test_11(self):
        a = incele(11)
        self.assertTrue(a["germain"])
        self.assertEqual(a["sonuc"], "Sonuç: 11 Sophie Germain asalıdır.")
        self.assertIn("İki koşul da sağlanıyor.", basliklar(11))

    def test_7_ve_9(self):
        self.assertIn("15 = 3 × 5", [a[2] for a in incele(7)["adimlar"]])
        self.assertIn("19 asal olmasına rağmen 9 asal değil.", basliklar(9))

    def test_zincir_ve_buyuk_sayi(self):
        self.assertEqual(incele(89)["zincir"], [89, 179, 359, 719, 1439, 2879])
        self.assertTrue(incele(2**61 - 1)["adimlar"][1][0] == "evet")

    def test_girdi(self):
        self.assertEqual(girdi_oku(" 1.000.003 "), (1_000_003, None))
        self.assertEqual(girdi_oku("-5")[0], -5)
        self.assertIsNotNone(girdi_oku("abc")[1])
        self.assertIsNotNone(girdi_oku("1" + "0" * 25)[1])


class IstatistikTestleri(unittest.TestCase):
    def test_gruplar_toplamla_tutarli(self):
        gruplar = istatistik.gruplar(VERI, 1, 10**6, 100_000)
        self.assertEqual(sum(g["asal"] for g in gruplar), 78498)
        self.assertEqual(sum(g["germain"] for g in gruplar), 7746)

    def test_hipotezler(self):
        self.assertEqual(istatistik.h2(VERI)[0], "desteklendi")
        self.assertEqual(istatistik.h3(VERI)[0], "desteklendi")
        self.assertEqual(istatistik.h2(VeriKumesi(100))[0], "yetersiz")

    def test_bilinen_sonuclarda_istisna_yok(self):
        for _, kontrol, istisna in istatistik.bilinen_sonuclar(VERI):
            self.assertGreater(kontrol, 7000)
            self.assertEqual(istisna, 0)

    def test_son_basamak_7_yok(self):
        self.assertEqual(istatistik.son_basamaklar(VERI.germainler)[7], 0)


class FiltreTestleri(unittest.TestCase):
    def test_zincir_en_az_4(self):
        self.assertEqual(len(filtre.filtrele(VERI, [filtre.zincir_en_az(4)])), 159)

    def test_q_bilesik_asallar(self):
        self.assertEqual(len(filtre.filtrele(VERI, [filtre.q_asal(False)], evren="asal")), 78498 - 7746)

    def test_ve_veya(self):
        kosullar = [filtre.aralik(11, 99), filtre.son_basamak([3])]
        self.assertEqual(filtre.filtrele(VERI, kosullar), [23, 53, 83])
        self.assertEqual(len(filtre.filtrele(VERI, kosullar, baglac="veya")), len([p for p in VERI.germainler if 11 <= p <= 99 or p % 10 == 3]))


if __name__ == "__main__":
    unittest.main()
