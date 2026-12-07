import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import disari
import filtre
from bicim import sayi
from sayfalar.ortak import YESIL, baslik, tablo

GOSTERILEN = 5000


class Ayiklama(ttk.Frame):
    def __init__(self, ust, uygulama):
        super().__init__(ust, padding=16)
        self.uygulama = uygulama
        self.sonuc = []
        baslik(self, "Ayıklama ve Filtreleme", "Hesaplanan asalları ve Germain asallarını aralık, basamak sayısı, son basamak, mod ve Cunningham zinciri gibi koşullara göre süzün.")

        govde = ttk.Frame(self)
        govde.pack(fill="both", expand=True)
        govde.columnconfigure(1, weight=1)
        govde.rowconfigure(0, weight=1)

        sol = ttk.LabelFrame(govde, text="Sorgu", padding=12)
        sol.grid(row=0, column=0, sticky="nsw", padx=(0, 14))
        self.evren = tk.StringVar(value="germain")
        self.baglac = tk.StringVar(value="ve")
        satir = ttk.Frame(sol)
        satir.pack(anchor="w")
        ttk.Radiobutton(satir, text="Germain asalları", variable=self.evren, value="germain").pack(side="left")
        ttk.Radiobutton(satir, text="Tüm asallar", variable=self.evren, value="asal").pack(side="left", padx=8)
        satir = ttk.Frame(sol)
        satir.pack(anchor="w", pady=(4, 10))
        ttk.Radiobutton(satir, text="Tüm koşullar (VE)", variable=self.baglac, value="ve").pack(side="left")
        ttk.Radiobutton(satir, text="En az biri (VEYA)", variable=self.baglac, value="veya").pack(side="left", padx=8)

        self.acik = {}
        self.alan = {}
        self._kosul(sol, "aralik", "Aralık", [("alt", "en az", 9), ("ust", "en çok", 9)])
        self._kosul(sol, "basamak", "Basamak sayısı", [("adet", "", 4)])
        self._kosul(sol, "son", "Son basamak", [("rakamlar", "ör. 1,3,9", 10)])
        self._kosul(sol, "mod", "p mod m = r", [("m", "m", 5), ("r", "r", 5)])
        self._kosul(sol, "q", "q = 2p + 1", [])
        self.q_durum = ttk.Combobox(self._son_satir, values=["asal", "bileşik"], state="readonly", width=8)
        self.q_durum.current(0)
        self.q_durum.pack(side="left")
        self._kosul(sol, "zincir", "Zincir uzunluğu ≥", [("k", "", 4)])

        ttk.Label(sol, text="Hazır örnekler", style="Soluk.TLabel").pack(anchor="w", pady=(12, 2))
        for ad, ayar in [
            ("10 < p < 100 ve son basamağı 3", {"aralik": ("11", "99"), "son": ("3",)}),
            ("p ≡ 3 (mod 10)", {"mod": ("10", "3")}),
            ("Üç basamaklı", {"basamak": ("3",)}),
            ("q bileşik olan asallar", {"q": (), "_evren": "asal", "_q": 1}),
            ("Zincir uzunluğu ≥ 4", {"zincir": ("4",)}),
        ]:
            ttk.Button(sol, text=ad, command=lambda a=ayar: self._hazir(a)).pack(fill="x", pady=1)

        satir = ttk.Frame(sol)
        satir.pack(fill="x", pady=(12, 0))
        self.azalan = tk.BooleanVar(value=False)
        ttk.Checkbutton(satir, text="Büyükten küçüğe", variable=self.azalan).pack(side="left")
        ttk.Button(satir, text="Filtrele", command=self.filtrele).pack(side="right")

        sag = ttk.LabelFrame(govde, text="Sonuçlar", padding=10)
        sag.grid(row=0, column=1, sticky="nsew")
        self.sayac = ttk.Label(sag, text="", font=("Segoe UI", 12, "bold"))
        self.sayac.pack(anchor="w")
        self.kosullar_yazi = ttk.Label(sag, text="", style="Soluk.TLabel", wraplength=700, justify="left")
        self.kosullar_yazi.pack(anchor="w", pady=(2, 6))
        kolonlar = [("p", "p", 120, "e"), ("q", "q = 2p + 1", 140, "e"), ("qasal", "q asal mı", 90, "center"), ("zincir", "Zincir uzunluğu", 120, "e")]
        cerceve, self.tablo = tablo(sag, kolonlar, yukseklik=18)
        cerceve.pack(fill="both", expand=True)
        self.tablo.bind("<Double-1>", self._analize_git)
        satir = ttk.Frame(sag)
        satir.pack(fill="x", pady=(6, 0))
        ttk.Label(satir, text="Satıra çift tıklayınca sayı analizi açılır.", style="Soluk.TLabel").pack(side="left")
        ttk.Button(satir, text="Sonuçları kaydet (CSV)", command=self._kaydet).pack(side="right")

    def _kosul(self, ust, ad, yazi, alanlar):
        satir = ttk.Frame(ust)
        satir.pack(fill="x", pady=2)
        self.acik[ad] = tk.BooleanVar(value=False)
        ttk.Checkbutton(satir, text=yazi, variable=self.acik[ad], width=18).pack(side="left")
        for anahtar, ipucu, genislik in alanlar:
            if ipucu and anahtar not in ("adet", "k"):
                ttk.Label(satir, text=ipucu, style="Soluk.TLabel").pack(side="left", padx=(4, 2))
            self.alan[f"{ad}.{anahtar}"] = tk.StringVar()
            ttk.Entry(satir, textvariable=self.alan[f"{ad}.{anahtar}"], width=genislik).pack(side="left")
        self._son_satir = satir

    def _hazir(self, ayar):
        for v in self.acik.values():
            v.set(False)
        for s in self.alan.values():
            s.set("")
        self.evren.set(ayar.get("_evren", "germain"))
        self.q_durum.current(ayar.get("_q", 0))
        for ad, degerler in ayar.items():
            if ad.startswith("_"):
                continue
            self.acik[ad].set(True)
            anahtarlar = [k for k in self.alan if k.startswith(ad + ".")]
            for anahtar, deger in zip(anahtarlar, degerler):
                self.alan[anahtar].set(deger)
        self.filtrele()

    def _sayi(self, anahtar):
        yazi = self.alan[anahtar].get().strip()
        return int(yazi) if yazi.lstrip("-").isdigit() else None

    def _kosullari_topla(self):
        kosullar, yazilar = [], []
        if self.acik["aralik"].get():
            alt, ust = self._sayi("aralik.alt"), self._sayi("aralik.ust")
            kosullar.append(filtre.aralik(alt, ust))
            yazilar.append(f"{sayi(alt) if alt is not None else '−∞'} ≤ p ≤ {sayi(ust) if ust is not None else '∞'}")
        if self.acik["basamak"].get():
            adet = self._sayi("basamak.adet")
            if not adet or adet < 1:
                raise ValueError("Basamak sayısı pozitif bir tam sayı olmalı.")
            kosullar.append(filtre.basamak(adet))
            yazilar.append(f"{adet} basamaklı")
        if self.acik["son"].get():
            rakamlar = [int(r) for r in self.alan["son.rakamlar"].get().replace(" ", "").split(",") if r.isdigit() and len(r) == 1]
            if not rakamlar:
                raise ValueError("Son basamak için 0–9 arası en az bir rakam yazın (ör. 1,3,9).")
            kosullar.append(filtre.son_basamak(rakamlar))
            yazilar.append(f"son basamak ∈ {{{', '.join(map(str, rakamlar))}}}")
        if self.acik["mod"].get():
            m, r = self._sayi("mod.m"), self._sayi("mod.r")
            if not m or m < 2 or r is None:
                raise ValueError("Mod için m ≥ 2 ve r tam sayı olmalı.")
            kosullar.append(filtre.mod(m, r))
            yazilar.append(f"p ≡ {r} (mod {m})")
        if self.acik["q"].get():
            asal = self.q_durum.get() == "asal"
            kosullar.append(filtre.q_asal(asal))
            yazilar.append(f"2p + 1 {'asal' if asal else 'bileşik'}")
        if self.acik["zincir"].get():
            k = self._sayi("zincir.k")
            if not k or k < 1:
                raise ValueError("Zincir uzunluğu pozitif bir tam sayı olmalı.")
            kosullar.append(filtre.zincir_en_az(k))
            yazilar.append(f"zincir uzunluğu ≥ {k}")
        return kosullar, yazilar

    def filtrele(self):
        veri = self.uygulama.veri
        if not veri:
            return
        try:
            kosullar, yazilar = self._kosullari_topla()
        except ValueError as e:
            messagebox.showwarning("Ayıklama", str(e))
            return
        self.sonuc = filtre.filtrele(veri, kosullar, self.evren.get(), self.baglac.get(), self.azalan.get())
        evren = "Germain asalı" if self.evren.get() == "germain" else "asal"
        toplam = len(veri.germainler) if self.evren.get() == "germain" else len(veri.asallar)
        self.sayac.configure(text=f"{sayi(len(self.sonuc))} sonuç  ·  {sayi(toplam)} {evren} içinden (p ≤ {sayi(veri.n)})")
        baglac = " VE " if self.baglac.get() == "ve" else " VEYA "
        self.kosullar_yazi.configure(text="Koşullar: " + (baglac.join(yazilar) if yazilar else "yok, hepsi listelendi"), foreground="")

        self.tablo.delete(*self.tablo.get_children())
        for p in self.sonuc[:GOSTERILEN]:
            self.tablo.insert("", "end", values=(sayi(p), sayi(2 * p + 1), "evet" if veri.asal_mi(2 * p + 1) else "hayır", veri.zincirler.get(p, "—")))
        if len(self.sonuc) > GOSTERILEN:
            self.kosullar_yazi.configure(text=self.kosullar_yazi.cget("text") + f"  ·  ilk {sayi(GOSTERILEN)} satır gösteriliyor, kayıtta hepsi var")

    def _analize_git(self, _):
        secim = self.tablo.selection()
        if secim:
            self.uygulama.analiz_ac(self.tablo.item(secim[0], "values")[0].replace(".", ""))

    def _kaydet(self):
        if not self.sonuc:
            return
        yol = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="germain-filtre-sonucu.csv", filetypes=[("CSV", "*.csv")])
        if yol:
            disari.sayi_listesi_csv(self.sonuc, self.uygulama.veri, yol)
            self.kosullar_yazi.configure(text=f"Kaydedildi: {yol}", foreground=YESIL)

    def yenile(self):
        self.filtrele()
