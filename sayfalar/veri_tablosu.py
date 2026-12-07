import math
import tkinter as tk
from bisect import bisect_left
from tkinter import ttk

from bicim import sayi
from sayfalar.ortak import baslik, tablo

GORUNUMLER = ["Tüm tam sayılar (1…N)", "Yalnızca asallar", "Yalnızca Germain asalları", "Asal ama 2p + 1 bileşik"]


class VeriTablosu(ttk.Frame):
    def __init__(self, ust, uygulama):
        super().__init__(ust, padding=16)
        self.uygulama = uygulama
        self.sayfa = 0
        self.kaynak = []
        self.vurgulu = None
        baslik(self, "Veri Tablosu", "Her satır bir p sayısı için iki koşulu gösterir: p asal mı, 2p + 1 asal mı. Satıra çift tıklayınca o sayının analizi açılır.")

        ust_satir = ttk.Frame(self)
        ust_satir.pack(fill="x", pady=(0, 8))
        ttk.Label(ust_satir, text="Görünüm:").pack(side="left")
        self.gorunum = ttk.Combobox(ust_satir, values=GORUNUMLER, state="readonly", width=26)
        self.gorunum.current(0)
        self.gorunum.pack(side="left", padx=(6, 14))
        self.gorunum.bind("<<ComboboxSelected>>", lambda e: self.yenile())
        self.azalan = tk.BooleanVar(value=False)
        ttk.Checkbutton(ust_satir, text="Büyükten küçüğe", variable=self.azalan, command=self.yenile).pack(side="left")
        ttk.Label(ust_satir, text="Satır / sayfa:").pack(side="left", padx=(14, 4))
        self.boy = ttk.Combobox(ust_satir, values=[25, 50, 100, 200], state="readonly", width=5)
        self.boy.set(50)
        self.boy.pack(side="left")
        self.boy.bind("<<ComboboxSelected>>", lambda e: self.yenile())
        ttk.Label(ust_satir, text="Sayıya git:").pack(side="left", padx=(14, 4))
        self.aranan = tk.StringVar()
        g = ttk.Entry(ust_satir, textvariable=self.aranan, width=12)
        g.pack(side="left")
        g.bind("<Return>", lambda e: self.git())
        ttk.Button(ust_satir, text="Bul", command=self.git).pack(side="left", padx=4)

        self.bilgi = ttk.Label(self, text="", style="Soluk.TLabel")
        self.bilgi.pack(anchor="w")
        kolonlar = [("p", "p", 140, "e"), ("pasal", "p asal mı", 110, "center"), ("q", "2p + 1", 140, "e"), ("qasal", "q asal mı", 110, "center"), ("germain", "Germain mi", 110, "center")]
        cerceve, self.tablo = tablo(self, kolonlar, yukseklik=20)
        cerceve.pack(fill="both", expand=True, pady=6)
        self.tablo.tag_configure("germain", foreground="#1a7f37")
        self.tablo.bind("<Double-1>", self._analize_git)

        alt = ttk.Frame(self)
        alt.pack()
        ttk.Button(alt, text="⏮", width=4, command=lambda: self._sayfaya(0)).pack(side="left")
        ttk.Button(alt, text="◀", width=4, command=lambda: self._sayfaya(self.sayfa - 1)).pack(side="left", padx=4)
        self.sayfa_yazi = ttk.Label(alt, text="", width=22, anchor="center")
        self.sayfa_yazi.pack(side="left")
        ttk.Button(alt, text="▶", width=4, command=lambda: self._sayfaya(self.sayfa + 1)).pack(side="left", padx=4)
        ttk.Button(alt, text="⏭", width=4, command=lambda: self._sayfaya(10**12)).pack(side="left")

    def _kaynak(self):
        veri = self.uygulama.veri
        secim = self.gorunum.current()
        if secim == 0:
            return range(1, veri.n + 1)
        if secim == 1:
            return veri.asallar
        if secim == 2:
            return veri.germainler
        return [p for p in veri.asallar if p not in veri.germain_kume]

    def yenile(self):
        if not self.uygulama.veri:
            return
        self.kaynak = self._kaynak()
        self.vurgulu = None
        self._sayfaya(0)

    def _satir_sayisi(self):
        return int(self.boy.get())

    def _sayfaya(self, sayfa):
        veri = self.uygulama.veri
        toplam = len(self.kaynak)
        sayfa_sayisi = max(1, math.ceil(toplam / self._satir_sayisi()))
        self.sayfa = min(max(0, sayfa), sayfa_sayisi - 1)
        bas = self.sayfa * self._satir_sayisi()
        son = min(bas + self._satir_sayisi(), toplam)
        self.tablo.delete(*self.tablo.get_children())
        for i in range(bas, son):
            p = self.kaynak[toplam - 1 - i] if self.azalan.get() else self.kaynak[i]
            pa, qa = veri.asal_mi(p), veri.asal_mi(2 * p + 1)
            etiket = ["germain"] if pa and qa else []
            if p == self.vurgulu:
                etiket.append("vurgu")
            self.tablo.insert("", "end", iid=str(p), values=(sayi(p), "✓ evet" if pa else "✗ hayır", sayi(2 * p + 1), "✓ evet" if qa else "✗ hayır", "evet" if pa and qa else "hayır"), tags=etiket)
        self.sayfa_yazi.configure(text=f"Sayfa {sayi(self.sayfa + 1)} / {sayi(sayfa_sayisi)}")
        self.bilgi.configure(text=f"{sayi(toplam)} satır · p ≤ {sayi(veri.n)}")

    def git(self):
        yazi = self.aranan.get().replace(".", "").strip()
        if not yazi.isdigit():
            return
        p = int(yazi)
        kaynak = self.kaynak
        if isinstance(kaynak, range):
            konum = p - 1 if 1 <= p <= len(kaynak) else -1
        else:
            konum = bisect_left(kaynak, p)
            if konum >= len(kaynak) or kaynak[konum] != p:
                konum = -1
        if konum < 0:
            self.bilgi.configure(text=f"{sayi(p)} bu görünümde yok.")
            return
        if self.azalan.get():
            konum = len(kaynak) - 1 - konum
        self.vurgulu = p
        self._sayfaya(konum // self._satir_sayisi())
        self.tablo.see(str(p))
        self.tablo.selection_set(str(p))

    def _analize_git(self, _):
        secim = self.tablo.selection()
        if secim:
            self.uygulama.analiz_ac(secim[0])
