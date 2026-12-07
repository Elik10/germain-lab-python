import unittest

import sifre

HOCANIN_TABLOSU = [
    ("A", 2, 7, "07"), ("B", 3, 10, "10"), ("C", 5, 16, "16"), ("Ç", 11, 34, "34"), ("D", 23, 70, "70"),
    ("E", 29, 88, "88"), ("F", 41, 124, "33"), ("G", 53, 160, "69"), ("Ğ", 83, 250, "68"), ("H", 89, 268, "86"),
    ("I", 113, 340, "67"), ("İ", 131, 394, "30"), ("J", 173, 520, "65"), ("K", 179, 538, "83"), ("L", 191, 574, "28"),
    ("M", 233, 700, "63"), ("N", 239, 718, "81"), ("O", 251, 754, "26"), ("Ö", 281, 844, "25"), ("P", 293, 880, "61"),
    ("R", 359, 1078, "77"), ("S", 419, 1258, "75"), ("Ş", 431, 1294, "20"), ("T", 443, 1330, "56"), ("U", 491, 1474, "18"),
    ("Ü", 509, 1528, "72"), ("V", 593, 1780, "51"), ("Y", 641, 1924, "13"), ("Z", 653, 1960, "49"),
]


class SifreTestleri(unittest.TestCase):
    def test_tablo_hocanin_tablosuyla_ayni(self):
        tablo = [(s["harf"], s["p"], s["toplam"], sifre.kod_yaz(s["kod"])) for s in sifre.tablo()]
        self.assertEqual(tablo, HOCANIN_TABLOSU)

    def test_hocanin_adimlari(self):
        a = sifre.tablo()[0]
        self.assertEqual((a["p"], a["iki_kat"], a["q"], a["toplam"], a["bolum"], a["kod"]), (2, 4, 5, 7, 0, 7))
        for s in sifre.tablo():
            self.assertEqual(s["bolum"] * 91 + s["kod"], s["toplam"])

    def test_sifrele(self):
        self.assertEqual(sifre.sifrele("ASAL"), ("07-75-07-28", []))
        self.assertEqual(sifre.sifrele("asal")[0], "07-75-07-28")
        self.assertEqual(sifre.sifrele("i")[0], "30")
        self.assertEqual(sifre.sifrele("ı")[0], "67")
        self.assertEqual(sifre.sifrele("  güvenli   asal ")[0], "69-72-51-88-81-28-30 / 07-75-07-28")
        self.assertEqual(sifre.sifrele("Q1 AW"), ("07", ["Q", "1", "W"]))

    def test_coz(self):
        for girdi in ["07-75-07-28", "07 75 07 28", "07750728", "7-75-7-28", "07.75,07;28"]:
            self.assertEqual(sifre.coz(girdi), ("ASAL", []))
        self.assertEqual(sifre.coz("07-75-07-28 / 34")[0], "ASAL Ç")
        metin, sorunlar = sifre.coz("07-99-075")
        self.assertEqual(metin, "A??")
        self.assertEqual(len(sorunlar), 2)

    def test_butun_harfler_geri_cozulur(self):
        hepsi = "".join(sifre.HARFLER)
        self.assertEqual(sifre.coz(sifre.sifrele(hepsi)[0]), (hepsi, []))

    def test_neden_91(self):
        self.assertEqual([m["mod"] for m in sifre.modul_tara(29, 100) if m["cozulebilir"]], [91])
        self.assertEqual(sifre.sonraki_cakismasiz(91), 101)
        self.assertEqual(sifre.modul_incele(90)["farkli"], 6)
        self.assertEqual(len(sifre.modul_incele(89)["cakismalar"]), 1)

    def test_gecersiz_modul(self):
        with self.assertRaises(ValueError):
            sifre.tablo(1)


if __name__ == "__main__":
    unittest.main()
