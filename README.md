# Germain Lab (Python)

Sophie Germain asallarını hesaplayan, inceleyen ve 29 harflik bir şifrede kullanan masaüstü uygulaması. Sadece Python'un kendi kütüphaneleriyle yazıldı (arayüz tkinter), ek bir şey kurmak gerekmiyor.

p ve 2p + 1 birlikte asalsa p bir Sophie Germain asalıdır, 2p + 1'e de güvenli asal denir.

## Çalıştırma

Python 3.10 veya üstü yeterli.

```
python main.py
```

Testler:

```
python -m unittest discover testler
```

## Sekmeler

- **Ana Panel:** N'ye kadar asalları ve Germain asallarını hesaplar (kalbur, segmentli kalbur ya da deneme bölmesi). Hızlı sorgu ve CSV/JSON kaydetme.
- **Sayı Analizi:** Bir sayının neden Germain asalı olduğunu ya da olmadığını adım adım gösterir; çarpanlar, güvenli asal, Cunningham zinciri.
- **Şifreleme:** n. harf için n. Germain asalı p alınır, 2p + 1 bulunur, p ile toplanır, içinde kaç tane 91 olduğuna bakılır, kalan şifredir. Şifreleme, çözme, adım adım hesap ve "neden mod 91" incelemesi.
- **Ayıklama:** Aralık, basamak, son basamak, mod, 2p + 1'in asallığı ve zincir uzunluğuna göre süzme.
- **Veri Tablosu:** Her sayı için p ve 2p + 1'in asal olup olmadığı, sayfalı.
- **Grafikler:** Dağılım, kümülatif sayı (Hardy–Littlewood tahminiyle), gruplardaki oran, ardışık farklar, son basamak.
- **Performans:** Üç algoritmanın süre karşılaştırması ve çıktılarının aynı olup olmadığının kontrolü.
- **Araştırma:** Hipotezlerin hesaplanan veriye göre değerlendirildiği rapor.

## Dosyalar

| Dosya | İçerik |
|---|---|
| `asal.py` | kalbur, deneme bölmesi, Miller–Rabin, çarpanlara ayırma |
| `germain.py` | Germain algoritmaları, Cunningham zinciri, veri kümesi |
| `sifre.py` | 29 harflik şifre |
| `analiz.py` | adım adım sayı analizi |
| `istatistik.py` | dağılım, Hardy–Littlewood tahmini, hipotezler |
| `filtre.py` | ayıklama koşulları |
| `olcum.py` | performans ölçümü |
| `disari.py` | CSV / JSON kaydetme |
| `grafik.py` | Canvas üzerine çubuk ve çizgi grafik |
| `sayfalar/` | sekmeler |
| `testler/` | birim testleri |
