import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import disari
from bicim import sayi, sure, ust_yaz, yuzde
from germain import ALGORITMALAR
from istatistik import ozet
from sayfalar.ortak import YESIL, baslik, metin_kutusu, metni_yaz


class AnaPanel(ttk.Frame):
    def __init__(self, ust, uygulama):
        super().__init__(ust, padding=16)
        self.uygulama = uygulama
        baslik(self, "Germain Lab", "p ve 2p + 1 birlikte asalsa p bir Sophie Germain asalıdır. Bir üst sınır N seçin; 1 ile N arasındaki asallar ve Germain asalları hesaplanır.")

        kutu = ttk.LabelFrame(self, text="Hesaplama", padding=12)
        kutu.pack(fill="x")
        satir = ttk.Frame(kutu)
        satir.pack(fill="x")
        ttk.Label(satir, text="Hazır sınırlar:").pack(side="left")
        for us in range(2, 7):
            ttk.Button(satir, text=f"10{ust_yaz(us)}", width=5, command=lambda u=us: self.n_yazi.set(str(10**u))).pack(side="left", padx=2)

        satir = ttk.Frame(kutu)
        satir.pack(fill="x", pady=(10, 0))
        ttk.Label(satir, text="Üst sınır N:").pack(side="left")
        self.n_yazi = tk.StringVar(value="100")
        giris = ttk.Entry(satir, textvariable=self.n_yazi, width=14)
        giris.pack(side="left", padx=(6, 16))
        giris.bind("<Return>", lambda e: self.hesapla())
        ttk.Label(satir, text="Algoritma:").pack(side="left")
        self.algoritma = ttk.Combobox(satir, values=list(ALGORITMALAR.values()), state="readonly", width=24)
        self.algoritma.current(0)
        self.algoritma.pack(side="left", padx=(6, 16))
        self.dugme = ttk.Button(satir, text="Hesapla", command=self.hesapla)
        self.dugme.pack(side="left")
        self.cubuk = ttk.Progressbar(satir, mode="indeterminate", length=140)
        self.durum = ttk.Label(kutu, text="", style="Soluk.TLabel")
        self.durum.pack(anchor="w", pady=(8, 0))

        self.kartlar = {}
        serit = ttk.Frame(self)
        serit.pack(fill="x", pady=14)
        for i, ad in enumerate(["İncelenen aralık", "Asal sayı", "Germain asalı", "Asallar içinde Germain oranı", "Hesaplama süresi", "Algoritma"]):
            kart = ttk.Frame(serit, padding=(10, 8), relief="solid", borderwidth=1)
            kart.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 6, 0))
            serit.columnconfigure(i, weight=1)
            ttk.Label(kart, text=ad, style="Soluk.TLabel").pack(anchor="w")
            deger = ttk.Label(kart, text="—", style="Deger.TLabel")
            deger.pack(anchor="w")
            self.kartlar[ad] = deger

        alt = ttk.Frame(self)
        alt.pack(fill="both", expand=True)
        alt.columnconfigure(1, weight=1)
        alt.rowconfigure(0, weight=1)
        sol = ttk.Frame(alt)
        sol.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        sorgu = ttk.LabelFrame(sol, text="Hızlı sorgu", padding=12)
        sorgu.pack(fill="x")
        self.sorgu_yazi = tk.StringVar()
        satir = ttk.Frame(sorgu)
        satir.pack(fill="x")
        g = ttk.Entry(satir, textvariable=self.sorgu_yazi, width=18)
        g.pack(side="left")
        g.bind("<Return>", lambda e: self.sorgula())
        ttk.Button(satir, text="Sorgula", command=self.sorgula).pack(side="left", padx=6)
        self.sorgu_sonuc = ttk.Label(sorgu, text="", wraplength=320, justify="left")
        self.sorgu_sonuc.pack(anchor="w", pady=(8, 0))

        aktar = ttk.LabelFrame(sol, text="Dışa aktar", padding=12)
        aktar.pack(fill="x", pady=(12, 0))
        ttk.Button(aktar, text="Germain listesi (CSV)", command=lambda: self.kaydet("germain")).pack(fill="x")
        ttk.Button(aktar, text="Asal listesi (CSV)", command=lambda: self.kaydet("asal")).pack(fill="x", pady=4)
        ttk.Button(aktar, text="Veri kümesi (JSON)", command=lambda: self.kaydet("json")).pack(fill="x")

        liste = ttk.LabelFrame(alt, text="Bulunan Sophie Germain asalları", padding=8)
        liste.grid(row=0, column=1, sticky="nsew")
        cerceve, self.liste = metin_kutusu(liste, yukseklik=8)
        cerceve.pack(fill="both", expand=True)

    def hesapla(self):
        yazi = self.n_yazi.get().replace(".", "").replace(" ", "")
        if not yazi.isdigit() or not 2 <= int(yazi) <= 10_000_000:
            messagebox.showwarning("Germain Lab", "N, 2 ile 10.000.000 arasında bir tam sayı olmalı.")
            return
        n = int(yazi)
        algoritma = list(ALGORITMALAR)[self.algoritma.current()]
        if algoritma == "deneme" and n > 1_000_000:
            messagebox.showwarning("Germain Lab", "Deneme bölmesi çok yavaş kalıyor, en fazla N = 1.000.000 ile çalıştırılabilir.")
            return
        self.dugme.configure(state="disabled")
        self.cubuk.pack(side="left", padx=10)
        self.cubuk.start(12)
        self.durum.configure(text=f"N = {sayi(n)} hesaplanıyor…", foreground="")
        self.uygulama.hesapla(n, algoritma)

    def hata(self, mesaj):
        self.cubuk.stop()
        self.cubuk.pack_forget()
        self.dugme.configure(state="normal")
        self.durum.configure(text=f"Hesaplama başarısız: {mesaj}", foreground="#c0392b")

    def yenile(self):
        veri = self.uygulama.veri
        self.cubuk.stop()
        self.cubuk.pack_forget()
        self.dugme.configure(state="normal")
        o = ozet(veri)
        self.kartlar["İncelenen aralık"].configure(text=f"1–{sayi(veri.n)}")
        self.kartlar["Asal sayı"].configure(text=sayi(o["asal"]))
        self.kartlar["Germain asalı"].configure(text=sayi(o["germain"]))
        self.kartlar["Asallar içinde Germain oranı"].configure(text=yuzde(o["oran"]) if o["oran"] is not None else "—")
        self.kartlar["Hesaplama süresi"].configure(text=sure(veri.sure))
        self.kartlar["Algoritma"].configure(text=ALGORITMALAR[veri.algoritma], style="DegerKucuk.TLabel")
        self.durum.configure(text=f"Tamamlandı · N = {sayi(veri.n)} · kalbur 2N + 1 = {sayi(2 * veri.n + 1)} değerine kadar çalıştı", foreground=YESIL)

        ilk = veri.germainler[:120]
        parcalar = [f"{sayi(p)} → {sayi(2 * p + 1)}\n" for p in ilk]
        if len(veri.germainler) > len(ilk):
            parcalar.append((f"\nToplam {sayi(len(veri.germainler))} sayı, ilk {len(ilk)} tanesi gösteriliyor. Hepsi Veri Tablosu sekmesinde.", "soluk"))
        metni_yaz(self.liste, parcalar)
        self.sorgu_sonuc.configure(text="")

    def sorgula(self):
        veri = self.uygulama.veri
        yazi = self.sorgu_yazi.get().replace(".", "").replace(" ", "")
        if not veri or not yazi.isdigit():
            self.sorgu_sonuc.configure(text="Pozitif bir tam sayı girin.", foreground="")
            return
        p = int(yazi)
        if p > veri.n:
            self.sorgu_sonuc.configure(text=f"{sayi(p)} hesaplanan aralığın dışında (N = {sayi(veri.n)}). Sayı Analizi sekmesini kullanın.", foreground="")
        elif p in veri.germain_kume:
            self.sorgu_sonuc.configure(text=f"{sayi(p)} bir Sophie Germain asalı: 2 · {sayi(p)} + 1 = {sayi(2 * p + 1)} de asal.", foreground=YESIL)
        elif veri.asal_mi(p):
            self.sorgu_sonuc.configure(text=f"{sayi(p)} asal ama 2 · {sayi(p)} + 1 = {sayi(2 * p + 1)} asal değil.", foreground="#c0392b")
        else:
            self.sorgu_sonuc.configure(text=f"{sayi(p)} asal değil.", foreground="#c0392b")

    def kaydet(self, tur):
        veri = self.uygulama.veri
        if not veri:
            return
        uzanti = ".json" if tur == "json" else ".csv"
        ad = {"germain": "germain-listesi", "asal": "asal-listesi", "json": "germain-veri"}[tur]
        yol = filedialog.asksaveasfilename(defaultextension=uzanti, initialfile=f"{ad}-{veri.n}{uzanti}", filetypes=[("Dosya", f"*{uzanti}")])
        if not yol:
            return
        if tur == "germain":
            disari.germain_csv(veri, yol)
        elif tur == "asal":
            disari.asal_csv(veri, yol)
        else:
            disari.veri_json(veri, yol)
        self.durum.configure(text=f"Kaydedildi: {yol}", foreground=YESIL)
