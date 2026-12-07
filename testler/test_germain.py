import unittest

from germain import VeriKumesi, denemeyle, germain_mi, kalburla, segmentli, zincir


class GermainTestleri(unittest.TestCase):
    def test_ilk_on(self):
        self.assertEqual(kalburla(100)[1], [2, 3, 5, 11, 23, 29, 41, 53, 83, 89])

    def test_tanim(self):
        self.assertTrue(germain_mi(11))
        self.assertFalse(germain_mi(7))
        self.assertFalse(germain_mi(9))
        self.assertTrue(germain_mi(1_122_659))

    def test_bilinen_sayimlar(self):
        self.assertEqual(len(kalburla(10**5)[1]), 1171)
        self.assertEqual(len(kalburla(10**6)[1]), 7746)

    def test_uc_algoritma_ayni_listeyi_verir(self):
        for n in [0, 1, 2, 3, 10, 89, 90, 1000, 32_768, 50_000]:
            beklenen = kalburla(n)[1]
            self.assertEqual(denemeyle(n), beklenen, n)
            self.assertEqual(segmentli(n), beklenen, n)
            self.assertEqual(segmentli(n, boy=97), beklenen, n)

    def test_cunningham_zinciri(self):
        self.assertEqual(zincir(89), [89, 179, 359, 719, 1439, 2879])
        self.assertEqual(zincir(2), [2, 5, 11, 23, 47])
        self.assertEqual(zincir(7), [7])

    def test_veri_kumesi(self):
        v = VeriKumesi(10**5, "segmentli")
        self.assertEqual(len(v.asallar), 9592)
        self.assertEqual(len(v.germainler), 1171)
        self.assertTrue(v.asal_mi(199_999))
        self.assertEqual(v.zincirler[89], 6)
        self.assertEqual(v.zincirler[2], 5)


if __name__ == "__main__":
    unittest.main()
