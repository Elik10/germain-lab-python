from tkinter import ttk

import istatistik
import olcum
from bicim import sayi, sure, yuzde
from germain import ALGORITMALAR
from sayfalar.ortak import metin_kutusu, metni_yaz

BASLIK = "Sophie Germain Asal Sayılarının Hesaplamalı İncelenmesi: Dağılım Analizi ve Algoritmik Performans Karşılaştırması"


class Arastirma(ttk.Frame):
    def __init__(self, ust, uygulama):
        super().__init__(ust, padding=16)
        self.uygulama = uygulama
        cerceve, self.metin = metin_kutusu(self, yukseklik=30)
        cerceve.pack(fill="both", expand=True)
        self.metin.configure(relief="flat", padx=24, pady=16)
        self.metin.tag_configure("dev", font=("Segoe UI", 16, "bold"), spacing3=8)
        self.metin.tag_configure("tablo", font=("Consolas", 10))

    def yenile(self):
        veri = self.uygulama.veri
        rapor = self.uygulama.son_olcum
        if not veri:
            return
        h1 = olcum.h1(rapor)
        h2 = istatistik.h2(veri)
        h3 = istatistik.h3(veri)
        p = []

        def bolum(no, ad):
            p.append((f"{no}. {ad}\n", "baslik"))

        p.append((BASLIK + "\n", "dev"))
        p.append((f"Bulgulardaki bütün sayılar bu bilgisayarda hesaplanan veri kümesinden (p ≤ {sayi(veri.n)}) ve son performans ölçümünden üretilir.\n", "soluk"))

        bolum(1, "Problem tanımı")
        p.append(
            "Bir p asal sayısı için 2p + 1 de asal ise p bir Sophie Germain asalıdır; q = 2p + 1 sayısına güvenli asal denir. Bu sayıların nasıl dağıldığı "
            "ve onları üreten algoritmaların pratikte nasıl davrandığı ölçüme dayalı olarak incelenebilir. Sonsuz sayıda Sophie Germain asalı olup "
            "olmadığı ise hâlâ kanıtlanmamış açık bir problemdir; bu çalışma bu soruyu yanıtlamayı amaçlamaz.\n"
        )
        bolum(2, "Amaç")
        p.append(
            "(1) Sophie Germain asallarını belirli bir üst sınıra kadar doğru ve doğrulanabilir şekilde hesaplayan bir yazılım geliştirmek; "
            "(2) bu asalların dağılımını, gözlenen oranlarını ve ardışık farklarını incelemek; (3) deneme bölmesi ile Eratosthenes kalburunu aynı "
            "çıktıyı üretme koşuluyla süre açısından karşılaştırmak.\n"
        )
        bolum(3, "Hipotezler")
        for ad, ifade, (_, kanit) in [("H1", olcum.H1_IFADE, h1), ("H2", istatistik.H2_IFADE, h2), ("H3", istatistik.H3_IFADE, h3)]:
            p += [(f"{ad}: ", "kalin"), f"{ifade}\n", (f"Ölçülen: {kanit}\n\n", "soluk")]

        bolum(4, "Yöntem")
        p.append(
            "Asallık testi: 1.000.000’dan küçük sayılarda √n’e kadar deneme bölmesi, daha büyüklerde 13 asal tabanlı deterministik Miller–Rabin testi "
            "(n < 3,317·10²⁴ için kesin sonuç verir). Toplu üretim: bytearray üzerinde Eratosthenes kalburu 2N + 1’e kadar çalıştırılır, böylece her p için "
            "2p + 1’in asallığı tek bir dizi erişimiyle okunur. Segmentli kalbur p aralığını ve karşılık gelen q aralığını parça parça kalburlar, bellek "
            "O(√N + S) olur. Performans ölçümünde her boyutta önce bir ısınma çalıştırması yapılır, sonra tekrarlanan ölçümlerin medyanı alınır ve "
            "algoritmaların çıktıları eleman eleman karşılaştırılır.\n"
        )
        bolum(5, "Matematiksel altyapı")
        p.append(
            "SG(p) = Asal(p) ∧ Asal(2p + 1). Kalburun zaman karmaşıklığı O(N log log N), deneme bölmesiyle toplu üretimin ise yaklaşık O(N√N / log N). "
            "Sayımların büyüme hızı için Hardy–Littlewood tahmini π_SG(N) ≈ 2C₂ ∫₂ᴺ dt / (ln t · ln 2t) kullanılır (C₂ ≈ 0,66016, ikiz asal sabiti). "
            "Bu tahmin kanıtlanmamış bir sanıdır, burada yalnızca gözlemle karşılaştırmak için kullanıldı.\n"
        )
        bolum(6, "Deney ortamı")
        if rapor:
            p.append(f"{rapor['ortam']}\nÖlçüm tarihi: {rapor['tarih']:%d.%m.%Y %H:%M}\n")
        else:
            p.append(("Henüz ölçüm yok. Performans sekmesinden bir ölçüm çalıştırın.\n", "soluk"))

        bolum(7, "Bulgular")
        p.append(("Sayımlar ve sezgisel tahmin\n", "kalin"))
        satirlar = [f"{'N':>12} {'Asal':>10} {'Germain':>9} {'Oran':>8} {'HL integral':>12} {'Hata':>8} {'HL basit':>10} {'Hata':>8}"]
        for e in istatistik.esikler(veri):
            hata_i = istatistik.goreli_hata(e["integral"], e["germain"]) if e["germain"] else 0
            hata_b = istatistik.goreli_hata(e["basit"], e["germain"]) if e["germain"] else 0
            oran = yuzde(e["oran"], 2) if e["oran"] is not None else "—"
            satirlar.append(f"{sayi(e['n']):>12} {sayi(e['asal']):>10} {sayi(e['germain']):>9} {oran:>8} {sayi(round(e['integral'])):>12} {yuzde(hata_i):>8} {sayi(round(e['basit'])):>10} {yuzde(hata_b):>8}")
        p.append(("\n".join(satirlar) + "\n\n", "tablo"))
        p.append(("Bilinen sonuçların hesaplamalı kontrolü\n", "kalin"))
        for ifade, kontrol, istisna in istatistik.bilinen_sonuclar(veri):
            p += ["  • ", (ifade, "kalin"), f" {sayi(kontrol)} durumda {sayi(istisna)} istisna.\n"]
        if rapor:
            p.append(("\nSüre (medyan)\n", "kalin"))
            olcumler = {(o["algoritma"], o["n"]): o for o in rapor["olcumler"] if o["durum"] == "tamam"}
            satirlar = [f"{'N':>12}" + "".join(f"{ALGORITMALAR[a]:>24}" for a in ALGORITMALAR)]
            for n in sorted({o["n"] for o in rapor["olcumler"]}):
                satirlar.append(f"{sayi(n):>12}" + "".join(f"{sure(olcumler[(a, n)]['medyan']) if (a, n) in olcumler else '—':>24}" for a in ALGORITMALAR))
            p.append(("\n".join(satirlar) + "\n", "tablo"))

        bolum(8, "Sınırlılıklar")
        p += [
            "  • Bütün sonuçlar sonlu bir aralığa aittir (en fazla p ≤ 10⁷). Gözlenen eğilimler sonsuz aralıklar için kanıt değildir.\n",
            "  • Süre ölçümleri donanıma, Python sürümüne ve arka plandaki işlere bağlıdır; farklı bilgisayarlarda farklı sonuç çıkar.\n",
            "  • Deneme bölmesi uzun sürdüğü için N ≤ 10⁶ ile sınırlandı.\n",
            "  • Hardy–Littlewood tahmini kanıtlanmamış bir sanıya dayanır.\n",
        ]
        bolum(9, "Sonuçlar")
        son = istatistik.esikler(veri)[-1]
        p.append(f"p ≤ {sayi(veri.n)} aralığında {sayi(son['asal'])} asal ve {sayi(son['germain'])} Sophie Germain asalı bulundu.\n")
        for ad, (durum, kanit) in [("H2", h2), ("H3", h3), ("H1", h1)]:
            if durum != "yetersiz":
                p.append(f"  • {ad}: {kanit}\n")

        bolum(10, "Akademik dürüstlük beyanı")
        p.append(
            "Sophie Germain asallarının tanımı, sayım değerleri, mod 6 ve son basamak özellikleri ile Hardy–Littlewood tahmini literatürde bilinen "
            "sonuçlardır ve bu çalışmada yeni keşif olarak sunulmamaktadır. Bu projenin katkısı doğrulanabilir bir hesaplama yazılımı, aynı çıktıyı "
            "üretme koşuluyla yapılan tekrarlanabilir performans deneyleri ve bunların gözlemlerle karşılaştırılmasıdır. Hiçbir sonlu bilgisayar "
            "taraması sonsuz sayıda Sophie Germain asalı olduğunu kanıtlayamaz.\n"
        )
        metni_yaz(self.metin, p)
