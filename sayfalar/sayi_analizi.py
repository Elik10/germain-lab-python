import tkinter as tk
from tkinter import ttk

from analiz import analiz_metni, girdi_oku, incele
from bicim import sayi
from sayfalar.ortak import baslik, metin_kutusu, metni_yaz

ORNEKLER = ["11", "7", "9", "89", "2", "1", "0", "-5", "1122659", "2305843009213693951"]
ISARET = {"evet": ("✓  ", "yesil"), "hayir": ("✗  ", "kirmizi"), "bilgi": ("•  ", "soluk")}


class SayiAnalizi(ttk.Frame):
    def __init__(self, ust, uygulama):
        super().__init__(ust, padding=16)
        self.uygulama = uygulama
        self.son = None
        self.gecmis = []
        baslik(self, "Sayı Analizi", "Bir tam sayı girin. p ve q = 2p + 1 sayılarının asal olup olmadığı ve sonucun gerekçesi adım adım gösterilir.")

        govde = ttk.Frame(self)
        govde.pack(fill="both", expand=True)
        govde.columnconfigure(1, weight=1)
        govde.rowconfigure(0, weight=1)
        sol = ttk.Frame(govde, width=300)
        sol.grid(row=0, column=0, sticky="ns", padx=(0, 14))

        girdi = ttk.LabelFrame(sol, text="Girdi", padding=12)
        girdi.pack(fill="x")
        ttk.Label(girdi, text="Tam sayı p (|p| ≤ 10²⁴)").pack(anchor="w")
        self.yazi = tk.StringVar()
        g = ttk.Entry(girdi, textvariable=self.yazi, font=("Consolas", 12))
        g.pack(fill="x", pady=6)
        g.bind("<Return>", lambda e: self.analiz_et())
        ttk.Button(girdi, text="Analiz et", command=self.analiz_et).pack(fill="x")
        ttk.Label(girdi, text="Örnekler", style="Soluk.TLabel").pack(anchor="w", pady=(10, 2))
        ornek = ttk.Frame(girdi)
        ornek.pack(fill="x")
        for i, s in enumerate(ORNEKLER):
            ttk.Button(ornek, text=s if len(s) < 9 else s[:6] + "…", width=8, command=lambda s=s: self.analiz_et(s)).grid(row=i // 3, column=i % 3, padx=1, pady=1)

        gecmis = ttk.LabelFrame(sol, text="Son sorgular", padding=8)
        gecmis.pack(fill="both", expand=True, pady=(12, 0))
        self.liste = tk.Listbox(gecmis, height=10, activestyle="none", font=("Consolas", 10), relief="flat")
        self.liste.pack(fill="both", expand=True)
        self.liste.bind("<<ListboxSelect>>", self._gecmisten)
        ttk.Button(gecmis, text="Geçmişi temizle", command=self._temizle).pack(fill="x", pady=(6, 0))

        sag = ttk.LabelFrame(govde, text="Sonuç", padding=8)
        sag.grid(row=0, column=1, sticky="nsew")
        cerceve, self.metin = metin_kutusu(sag, yukseklik=20)
        cerceve.pack(fill="both", expand=True)
        ttk.Button(sag, text="Analizi kopyala", command=self._kopyala).pack(anchor="e", pady=(6, 0))
        metni_yaz(self.metin, [("Analiz için bir sayı girin ya da bir örnek seçin.", "soluk")])

    def analiz_et(self, yazi=None):
        if yazi is not None:
            self.yazi.set(yazi)
        n, hata = girdi_oku(self.yazi.get())
        if hata:
            metni_yaz(self.metin, [("Geçersiz giriş: ", "kirmizi"), hata])
            return
        a = incele(n)
        self.son = a
        parcalar = [(a["sonuc"] + "\n\n", "buyuk")]
        for durum, baslik_, formul, aciklama in a["adimlar"]:
            isaret, renk = ISARET[durum]
            parcalar += [(isaret, renk), (baslik_ + "\n", "kalin")]
            if formul:
                parcalar += ["     ", (" " + formul + " ", "formul"), "\n"]
            if aciklama:
                parcalar += [("     " + aciklama + "\n", "soluk")]
            parcalar.append("\n")
        metni_yaz(self.metin, parcalar)

        etiket = f"{sayi(n)}  {'✓ Germain' if a['germain'] else '· değil'}"
        self.gecmis = [g for g in self.gecmis if g[0] != n][:29]
        self.gecmis.insert(0, (n, etiket))
        self.liste.delete(0, "end")
        for _, e in self.gecmis:
            self.liste.insert("end", e)

    def _gecmisten(self, _):
        secim = self.liste.curselection()
        if secim:
            self.analiz_et(str(self.gecmis[secim[0]][0]))

    def _temizle(self):
        self.gecmis = []
        self.liste.delete(0, "end")

    def _kopyala(self):
        if self.son:
            self.clipboard_clear()
            self.clipboard_append(analiz_metni(self.son))
