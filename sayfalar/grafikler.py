import math
import tkinter as tk
from tkinter import messagebox, ttk

import grafik
import istatistik
from bicim import ondalik, sayi
from sayfalar.ortak import baslik

SECENEKLER = [
    "1 · Asal ve Germain sayılarının dağılımı",
    "2 · Kümülatif Germain sayısı",
    "3 · Gruplarda Germain oranı",
    "4 · Ardışık Germain asalları arasındaki farklar",
    "5 · Germain asallarının son basamağı",
]


class Grafikler(ttk.Frame):
    def __init__(self, ust, uygulama):
        super().__init__(ust, padding=16)
        self.uygulama = uygulama
        baslik(self, "Grafikler", "Bütün grafikler hesaplanan veriden çizilir. Aralığı ve grup genişliğini değiştirip yeniden çizebilirsiniz.")

        satir = ttk.Frame(self)
        satir.pack(fill="x")
        self.secim = ttk.Combobox(satir, values=SECENEKLER, state="readonly", width=40)
        self.secim.current(0)
        self.secim.pack(side="left")
        self.secim.bind("<<ComboboxSelected>>", lambda e: self.ciz())
        self.bas, self.son, self.genislik = tk.StringVar(), tk.StringVar(), tk.StringVar()
        for yazi, degisken in [("Başlangıç", self.bas), ("Bitiş", self.son), ("Grup genişliği", self.genislik)]:
            ttk.Label(satir, text=yazi).pack(side="left", padx=(10, 4))
            ttk.Entry(satir, textvariable=degisken, width=9).pack(side="left")
        ttk.Button(satir, text="Uygula", command=self.ciz).pack(side="left", padx=10)
        self.tahmin = tk.BooleanVar(value=True)
        ttk.Checkbutton(satir, text="HL tahmini", variable=self.tahmin, command=self.ciz).pack(side="left")

        self.tuval = tk.Canvas(self, background="white", highlightthickness=1, highlightbackground="#d0d0d0")
        self.tuval.pack(fill="both", expand=True, pady=10)
        self.tuval.bind("<Configure>", lambda e: self.ciz())
        self.not_ = ttk.Label(self, text="", style="Soluk.TLabel", wraplength=1050, justify="left")
        self.not_.pack(anchor="w")

    def yenile(self):
        veri = self.uygulama.veri
        self.bas.set("1")
        self.son.set(str(veri.n))
        self.genislik.set(str(max(1, math.ceil(veri.n / 10))))
        self.ciz()

    def _aralik(self):
        veri = self.uygulama.veri
        try:
            bas, son, gen = int(self.bas.get()), int(self.son.get()), int(self.genislik.get())
        except ValueError:
            raise ValueError("Başlangıç, bitiş ve grup genişliği tam sayı olmalı.")
        bas, son = max(1, bas), min(son, veri.n)
        if son < bas or gen < 1:
            raise ValueError(f"Aralık 1 ile {sayi(veri.n)} arasında olmalı, grup genişliği pozitif olmalı.")
        if math.ceil((son - bas + 1) / gen) > 200:
            raise ValueError(f"En fazla 200 grup çizilebilir; bu aralık için grup genişliği en az {sayi(math.ceil((son - bas + 1) / 200))} olmalı.")
        return bas, son, gen

    def ciz(self):
        veri = self.uygulama.veri
        if not veri or self.tuval.winfo_width() < 50:
            return
        try:
            bas, son, gen = self._aralik()
        except ValueError as e:
            messagebox.showwarning("Grafikler", str(e))
            return
        secim = self.secim.current()
        g = [p for p in veri.germainler if bas <= p <= son]

        if secim == 0:
            gruplar = istatistik.gruplar(veri, bas, son, gen)
            grafik.cubuk_grafik(
                self.tuval,
                [grafik.kisa(x["alt"]) for x in gruplar],
                [("Asal sayılar", grafik.MAVI, [x["asal"] for x in gruplar]), ("Germain asalları", grafik.TURUNCU, [x["germain"] for x in gruplar])],
                "Grubun başlangıcı",
                "Adet",
                degerleri_yaz=len(gruplar) <= 12,
            )
            self.not_.configure(text=f"{sayi(bas)}–{sayi(son)} aralığı, {sayi(gen)} genişliğinde {len(gruplar)} gruba bölündü.")
        elif secim == 1:
            noktalar = istatistik.kumulatif(veri, bas, son)
            seriler = [("Gözlenen π_SG(x)", grafik.TURUNCU, noktalar)]
            if self.tahmin.get():
                adim = max(1, len(noktalar) // 60)
                seriler.append(("Hardy–Littlewood tahmini", grafik.YESIL, [(x, istatistik.hl_integral(x)) for x, _ in noktalar[::adim]]))
            grafik.cizgi_grafik(self.tuval, seriler, "x", "x’e kadar Germain asalı")
            self.not_.configure(text="Tahmin 2C₂ ∫ dt / (ln t · ln 2t) formülüyle çiziliyor; kanıtlanmamış bir sanıya dayanır, sadece karşılaştırma için.")
        elif secim == 2:
            gruplar = [x for x in istatistik.gruplar(veri, bas, son, gen) if x["oran"] is not None]
            noktalar = [((x["alt"] + x["ust"]) / 2, x["oran"] * 100) for x in gruplar]
            grafik.cizgi_grafik(self.tuval, [("Germain / asal oranı", grafik.TURUNCU, noktalar)], "Grubun ortası", "Oran (%)", y_bicim=lambda v: ondalik(v, 1))
            az = sum(1 for x in gruplar if x["asal"] < 30)
            self.not_.configure(text=f"{az} grupta 30’dan az asal var, bu grupların oranı birkaç sayıya bağlı." if az else "Her grupta Germain asalı sayısının asal sayısına oranı.")
        elif secim == 3:
            farklar = istatistik.farklar(g)
            en_sik = sorted(farklar.items(), key=lambda x: -x[1])[:40]
            en_sik.sort()
            grafik.cubuk_grafik(self.tuval, [str(f) for f, _ in en_sik], [("Kaç kez", grafik.TURUNCU, [a for _, a in en_sik])], "Ardışık iki Germain asalı arasındaki fark", "Kaç kez")
            if len(g) > 1:
                fark, adet = max(farklar.items(), key=lambda x: x[1])
                en_buyuk = max(b - a for a, b in zip(g, g[1:]))
                self.not_.configure(text=f"{sayi(len(g) - 1)} fark. Ortalama {ondalik((g[-1] - g[0]) / (len(g) - 1), 1)}, en sık {fark} ({sayi(adet)} kez), en büyük {sayi(en_buyuk)}. En sık 40 fark gösteriliyor.")
        else:
            rakamlar = istatistik.son_basamaklar(g)
            grafik.cubuk_grafik(self.tuval, [str(d) for d in range(10)], [("Germain asalı", grafik.TURUNCU, rakamlar)], "Son basamak", "Adet", degerleri_yaz=True)
            self.not_.configure(text=f"{sayi(len(g))} Germain asalı. p > 5 için son basamak 7 olamaz: p ≡ 7 (mod 10) ise 2p + 1 ≡ 5 (mod 10) olur ve 5’e bölünür. Yalnızca 1, 3 ve 9 mümkün (2 ve 5 sadece p = 2, 5 için).")
