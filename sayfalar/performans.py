import queue
import threading
import tkinter as tk
from tkinter import ttk

import grafik
import olcum
from bicim import sayi, sure, ust_yaz
from germain import ALGORITMALAR
from sayfalar.ortak import KIRMIZI, baslik, tablo

RENK = {"deneme": grafik.MAVI, "kalbur": grafik.TURUNCU, "segmentli": grafik.YESIL}


class Performans(ttk.Frame):
    def __init__(self, ust, uygulama):
        super().__init__(ust, padding=16)
        self.uygulama = uygulama
        self.kuyruk = queue.Queue()
        self.iptal = None
        baslik(
            self,
            "Performans Laboratuvarı",
            "Aynı Germain listesini üreten üç algoritma gerçek çalıştırmalarla karşılaştırılır: A, her aday için √n’e kadar deneme bölmesi; "
            "B, 2N + 1’e kadar Eratosthenes kalburu; C, p ve q aralıklarını parça parça kalburlayan segmentli kalbur. Süreler bu bilgisayarda ölçülür.",
        )

        ayar = ttk.LabelFrame(self, text="Deney ayarları", padding=12)
        ayar.pack(fill="x")
        satir = ttk.Frame(ayar)
        satir.pack(fill="x")
        ttk.Label(satir, text="Aralıklar (N):", width=14).pack(side="left")
        self.boyutlar = {}
        for n in olcum.BOYUTLAR:
            self.boyutlar[n] = tk.BooleanVar(value=n >= 1000)
            ttk.Checkbutton(satir, text=f"10{ust_yaz(len(str(n)) - 1)}", variable=self.boyutlar[n]).pack(side="left", padx=4)
        satir = ttk.Frame(ayar)
        satir.pack(fill="x", pady=6)
        ttk.Label(satir, text="Algoritmalar:", width=14).pack(side="left")
        self.algoritmalar = {}
        for ad, yazi in ALGORITMALAR.items():
            self.algoritmalar[ad] = tk.BooleanVar(value=True)
            ttk.Checkbutton(satir, text=yazi, variable=self.algoritmalar[ad]).pack(side="left", padx=4)
        satir = ttk.Frame(ayar)
        satir.pack(fill="x")
        ttk.Label(satir, text="Tekrar:", width=14).pack(side="left")
        self.tekrar = ttk.Combobox(satir, values=[3, 5, 9], state="readonly", width=4)
        self.tekrar.set(5)
        self.tekrar.pack(side="left", padx=4)
        self.dugme = ttk.Button(satir, text="Ölçümü başlat", command=self.baslat)
        self.dugme.pack(side="left", padx=14)
        self.cubuk = ttk.Progressbar(satir, length=260, maximum=1)
        self.cubuk.pack(side="left")
        self.durum = ttk.Label(satir, text="", style="Soluk.TLabel")
        self.durum.pack(side="left", padx=10)

        govde = ttk.Frame(self)
        govde.pack(fill="both", expand=True, pady=(12, 0))
        govde.columnconfigure(0, weight=3)
        govde.columnconfigure(1, weight=2)
        govde.rowconfigure(1, weight=1)
        kolonlar = [("alg", "Algoritma", 170, "w"), ("n", "N", 100, "e"), ("medyan", "Medyan", 90, "e"), ("az", "En az", 90, "e"), ("cok", "En çok", 90, "e"), ("g", "Germain", 80, "e"), ("dogru", "Çıktı", 70, "center")]
        cerceve, self.tablo = tablo(govde, kolonlar, yukseklik=12)
        cerceve.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(0, 12))
        self.tuval = tk.Canvas(govde, background="white", highlightthickness=1, highlightbackground="#d0d0d0", height=260)
        self.tuval.grid(row=0, column=1, sticky="nsew")
        self.tuval.bind("<Configure>", lambda e: self._ciz())
        self.sonuc = ttk.Label(govde, text="Henüz ölçüm yapılmadı.", wraplength=460, justify="left")
        self.sonuc.grid(row=1, column=1, sticky="nw", pady=(10, 0))

    def baslat(self):
        if self.iptal:
            self.iptal.set()
            return
        boyutlar = [n for n, v in self.boyutlar.items() if v.get()]
        algoritmalar = [a for a, v in self.algoritmalar.items() if v.get()]
        if not boyutlar or not algoritmalar:
            self.durum.configure(text="En az bir aralık ve bir algoritma seçin.")
            return
        self.iptal = threading.Event()
        self.dugme.configure(text="İptal et")
        ilerleme = lambda bitti, toplam, yazi: self.kuyruk.put(("ilerleme", bitti / toplam, yazi))
        tekrar = int(self.tekrar.get())

        def calis():
            try:
                self.kuyruk.put(("bitti", olcum.olc(boyutlar, algoritmalar, tekrar, ilerleme=ilerleme, iptal=self.iptal), None))
            except Exception as e:
                self.kuyruk.put(("hata", 0, str(e)))

        threading.Thread(target=calis, daemon=True).start()
        self.after(100, self._dinle)

    def _dinle(self):
        try:
            while True:
                tur, deger, yazi = self.kuyruk.get_nowait()
                if tur == "ilerleme":
                    self.cubuk["value"] = deger
                    self.durum.configure(text=yazi)
                    continue
                self.iptal = None
                self.dugme.configure(text="Ölçümü başlat")
                self.cubuk["value"] = 0
                if tur == "hata":
                    self.durum.configure(text=f"Ölçüm başarısız: {yazi}")
                elif deger is None:
                    self.durum.configure(text="Ölçüm iptal edildi.")
                else:
                    self.durum.configure(text=f"Bitti · toplam {sure(deger['toplam_sure'])} · {deger['ortam']}")
                    self.uygulama.olcum_geldi(deger)
                return
        except queue.Empty:
            self.after(100, self._dinle)

    def yenile(self):
        rapor = self.uygulama.son_olcum
        if not rapor:
            return
        self.tablo.delete(*self.tablo.get_children())
        for o in rapor["olcumler"]:
            if o["durum"] != "tamam":
                self.tablo.insert("", "end", values=(ALGORITMALAR[o["algoritma"]], sayi(o["n"]), "atlandı", "", "", "", ""))
                continue
            self.tablo.insert("", "end", values=(ALGORITMALAR[o["algoritma"]], sayi(o["n"]), sure(o["medyan"]), sure(o["en_az"]), sure(o["en_cok"]), sayi(o["germain"]), "✓" if o["dogru"] else "✗"))
        dogru = all(o.get("dogru", True) for o in rapor["olcumler"])
        _, kanit = olcum.h1(rapor)
        yazi = "Doğruluk kontrolü geçti: üç algoritma her aralıkta aynı listeyi üretti." if dogru else "Doğruluk kontrolü BAŞARISIZ: algoritmalar farklı liste üretti."
        self.sonuc.configure(text=f"{yazi} Süreler {rapor['tekrar']} tekrarın medyanı.\n\nH1: {kanit}", foreground="" if dogru else KIRMIZI)
        self._ciz()

    def _ciz(self):
        rapor = self.uygulama.son_olcum
        if not rapor:
            return
        seriler = []
        for ad in ALGORITMALAR:
            noktalar = [(o["n"], o["medyan"]) for o in rapor["olcumler"] if o["algoritma"] == ad and o["durum"] == "tamam"]
            if noktalar:
                seriler.append((ALGORITMALAR[ad], RENK[ad], noktalar))
        grafik.cizgi_grafik(self.tuval, seriler, "N (log)", "Medyan süre (log)", y_bicim=sure, log=True)
