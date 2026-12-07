import tkinter as tk
from tkinter import ttk

import sifre
from sayfalar.ortak import GRI, KIRMIZI, YESIL, KaydirmaliSayfa, baslik, metin_kutusu, metni_yaz, tablo

ORNEKLER = ["ASAL", "SOPHIE GERMAIN", "GÜVENLİ ASAL", "TÜBİTAK"]


class Sifreleme(KaydirmaliSayfa):
    def __init__(self, ust, uygulama):
        super().__init__(ust)
        self.uygulama = uygulama
        ic = self.ic
        baslik(
            ic,
            "Germain Şifresi",
            "Alfabenin n. harfi için n. Sophie Germain asalı p alınır. p 2 ile çarpılıp 1 eklenir, böylece güvenli asal q = 2p + 1 bulunur. "
            "Sonra p ile q toplanır ve toplamın içinde kaç tane 91 olduğuna bakılır; kalan şifredir. "
            "Örneğin A için ilk Germain asalı 2: 2 · 2 = 4, 4 + 1 = 5, 5 + 2 = 7. 7’nin içinde 0 tane 91 var, kalan 7, yani A’nın şifresi 07.",
        )

        ikili = ttk.Frame(ic)
        ikili.pack(fill="x")
        ikili.columnconfigure(0, weight=1)
        ikili.columnconfigure(1, weight=1)

        sol = ttk.LabelFrame(ikili, text="Şifrele", padding=12)
        sol.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        ttk.Label(sol, text="Küçük harfler Türkçe kurala göre büyütülür (i → İ, ı → I).", style="Soluk.TLabel").pack(anchor="w")
        self.duz = tk.Text(sol, height=3, font=("Segoe UI", 11), relief="solid", borderwidth=1, padx=8, pady=6)
        self.duz.pack(fill="x", pady=6)
        self.duz.insert("1.0", "ASAL")
        self.duz.bind("<KeyRelease>", lambda e: self.sifrele())
        satir = ttk.Frame(sol)
        satir.pack(fill="x")
        for o in ORNEKLER:
            ttk.Button(satir, text=o, command=lambda o=o: self._ornek(o)).pack(side="left", padx=(0, 4))
        ttk.Label(sol, text="Kodlar", style="Soluk.TLabel").pack(anchor="w", pady=(10, 0))
        self.kodlar = tk.StringVar()
        ttk.Entry(sol, textvariable=self.kodlar, state="readonly", font=("Consolas", 13, "bold")).pack(fill="x")
        self.uyari = ttk.Label(sol, text="", foreground=KIRMIZI, wraplength=480)
        self.uyari.pack(anchor="w")
        satir = ttk.Frame(sol)
        satir.pack(fill="x", pady=(6, 0))
        ttk.Button(satir, text="Kodları kopyala", command=self._kopyala).pack(side="left")
        ttk.Button(satir, text="Çözücüye aktar →", command=self._aktar).pack(side="left", padx=6)

        sag = ttk.LabelFrame(ikili, text="Çöz", padding=12)
        sag.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        ttk.Label(sag, text="Kelimeleri “/” ile ayırın. Kodların arasına “-”, boşluk koyabilir ya da bitişik yazabilirsiniz.", style="Soluk.TLabel", wraplength=480).pack(anchor="w")
        self.kodlu = tk.Text(sag, height=3, font=("Consolas", 11), relief="solid", borderwidth=1, padx=8, pady=6)
        self.kodlu.pack(fill="x", pady=6)
        self.kodlu.insert("1.0", "07-75-07-28")
        self.kodlu.bind("<KeyRelease>", lambda e: self.coz())
        ttk.Label(sag, text="Metin", style="Soluk.TLabel").pack(anchor="w", pady=(10, 0))
        self.cozulen = ttk.Label(sag, text="", font=("Segoe UI", 14, "bold"))
        self.cozulen.pack(anchor="w")
        self.sorunlar = ttk.Label(sag, text="", foreground=KIRMIZI, wraplength=480, justify="left")
        self.sorunlar.pack(anchor="w")

        adim = ttk.LabelFrame(ic, text="Adım adım hesap", padding=10)
        adim.pack(fill="x", pady=(14, 0))
        ttk.Label(adim, text="Metindeki her harf için: p’yi 2 ile çarp, 1 ekle, p’yi ekle, içinde kaç tane 91 olduğuna bak. Kalan şifredir.", style="Soluk.TLabel").pack(anchor="w")
        cerceve, self.adimlar = metin_kutusu(adim, yukseklik=8)
        cerceve.pack(fill="x", pady=(6, 0))

        tab = ttk.LabelFrame(ic, text="Şifreleme tablosu (metinde geçen harfler sarı)", padding=10)
        tab.pack(fill="x", pady=(14, 0))
        kolonlar = [
            ("sira", "Sıra (n)", 60, "e"),
            ("harf", "Harf", 50, "center"),
            ("p", "Germain asalı p", 110, "e"),
            ("iki", "2p", 70, "e"),
            ("q", "Güvenli asal q = 2p + 1", 160, "e"),
            ("toplam", "p + q", 80, "e"),
            ("bolum", "İçindeki 91 sayısı", 130, "e"),
            ("kod", "Kalan = şifre", 100, "e"),
        ]
        cerceve, self.tablo = tablo(tab, kolonlar, yukseklik=29)
        cerceve.pack(fill="x")
        for s in sifre.tablo():
            self.tablo.insert("", "end", iid=s["harf"], values=(s["sira"], s["harf"], s["p"], s["iki_kat"], s["q"], s["toplam"], s["bolum"], sifre.kod_yaz(s["kod"])))

        self._neden_91(ic)
        self.sifrele()
        self.coz()

    def _neden_91(self, ic):
        kutu = ttk.LabelFrame(ic, text="Neden mod 91?", padding=12)
        kutu.pack(fill="x", pady=(14, 0))
        self.tarama = sifre.modul_tara(29, 100)
        temiz = [t["mod"] for t in self.tarama if t["cozulebilir"]]
        adaylar = sum(1 for t in self.tarama if t["mod"] % 2 and t["mod"] % 3)
        sonraki = sifre.sonraki_cakismasiz(91)
        aciklama = (
            "Bir modülün bu şifrede işe yaraması için her harf farklı kod almalı (yoksa çözerken hangi harf olduğu bilinemez), "
            "bunun için en az 29 kalan gerekir: m ≥ 29. Kodlar iki basamaklı kalmalı (00–99): m ≤ 100.\n\n"
            f"29 ile 100 arasındaki {len(self.tarama)} modülden "
            + (f"yalnızca {temiz[0]} hiç çakışma üretmiyor." if len(temiz) == 1 else f"çakışmasız olanlar: {', '.join(map(str, temiz)) or 'yok'}.")
            + (f" 91’den sonraki ilk çakışmasız modül {sonraki}, onda da kodlar üç basamağa çıkabiliyor." if sonraki else "")
            + "\n\nBunun bir kısmı yapıdan geliyor: p + q = 3p + 1 her zaman 3’e bölününce 1 kalanını verir, yani 3’ün katı olan modüllerde "
            "kalanların sadece üçte biri kullanılabilir. p = 2 dışındaki bütün Germain asalları tek olduğu için 3p + 1 çifttir, çift modüllerde de "
            f"kodlar çift kalanlara sıkışır. Geriye kalan {adaylar} aday modülden (tek ve 3’e bölünmeyen) de sadece "
            f"{', '.join(map(str, temiz))} çakışmasız. 91 = 7 × 13."
        )
        ttk.Label(kutu, text=aciklama, wraplength=1000, justify="left").pack(anchor="w")

        satir = ttk.Frame(kutu)
        satir.pack(fill="x", pady=(12, 4))
        ttk.Label(satir, text="Modül m:").pack(side="left")
        self.mod = tk.IntVar(value=91)
        ttk.Spinbox(satir, from_=29, to=100, textvariable=self.mod, width=6, command=self.mod_ciz).pack(side="left", padx=6)
        ttk.Button(satir, text="91’e dön", command=lambda: (self.mod.set(91), self.mod_ciz())).pack(side="left")
        self.mod_bilgi = ttk.Label(satir, text="", font=("Segoe UI", 10, "bold"))
        self.mod_bilgi.pack(side="left", padx=16)

        self.serit = tk.Canvas(kutu, height=110, background="white", highlightthickness=0)
        self.serit.pack(fill="x", pady=4)
        self.serit.bind("<Configure>", lambda e: self.mod_ciz())
        self.serit.bind("<Button-1>", self._seritten_sec)
        ttk.Label(kutu, text="Sütun yüksekliği o modülde kaç harfin farklı kod aldığını gösterir, yeşil sütun çakışmasız. Sütuna tıklayarak seçebilirsiniz.", style="Soluk.TLabel").pack(anchor="w")
        ttk.Label(kutu, text="Kalan haritası (mavi: tek harf, kırmızı: çakışma, boş: kullanılmayan kalan)", style="Soluk.TLabel").pack(anchor="w", pady=(10, 2))
        self.harita = tk.Canvas(kutu, height=420, background="white", highlightthickness=0)
        self.harita.pack(fill="x")
        self.harita.bind("<Configure>", lambda e: self.mod_ciz())

    def _ornek(self, metin):
        self.duz.delete("1.0", "end")
        self.duz.insert("1.0", metin)
        self.sifrele()

    def sifrele(self):
        metin = self.duz.get("1.0", "end").strip()
        kodlar, bilinmeyen = sifre.sifrele(metin)
        self.kodlar.set(kodlar)
        self.uyari.configure(text=f"{', '.join(bilinmeyen)} şifrelenmedi; tabloda yalnızca 29 harf var." if bilinmeyen else "")

        gecen = []
        for h in sifre.turkce_buyut(metin):
            if h in sifre.HARFLER and h not in gecen:
                gecen.append(h)
        for s in sifre.tablo():
            self.tablo.item(s["harf"], tags=("vurgu",) if s["harf"] in gecen else ())

        satirlar = {s["harf"]: s for s in sifre.tablo()}
        parcalar = []
        for h in gecen:
            s = satirlar[h]
            parcalar += [(f"{h}", "buyuk"), f"  ({s['sira']}. Germain asalı p = {s['p']}):  "]
            parcalar.append((f" 2 · {s['p']} = {s['iki_kat']} → {s['iki_kat']} + 1 = {s['q']} → {s['q']} + {s['p']} = {s['toplam']} ", "formul"))
            if s["bolum"]:
                parcalar.append(f"   {s['toplam']} içinde {s['bolum']} tane 91 var ({s['bolum']} · 91 = {s['bolum'] * 91}), kalan {s['toplam']} − {s['bolum'] * 91} = {s['kod']} → şifre ")
            else:
                parcalar.append(f"   {s['toplam']} içinde 0 tane 91 var, kalan {s['kod']} → şifre ")
            parcalar += [(sifre.kod_yaz(s["kod"]), "mavi"), "\n\n"]
        metni_yaz(self.adimlar, parcalar or [("Metne alfabeden bir harf yazın.", "soluk")])
        self.adimlar.configure(height=max(3, min(2 * len(gecen), 30)))

    def coz(self):
        metin, sorunlar = sifre.coz(self.kodlu.get("1.0", "end").strip())
        self.cozulen.configure(text=metin or "—")
        self.sorunlar.configure(text="\n".join(sorunlar))

    def _kopyala(self):
        self.clipboard_clear()
        self.clipboard_append(self.kodlar.get())

    def _aktar(self):
        self.kodlu.delete("1.0", "end")
        self.kodlu.insert("1.0", self.kodlar.get())
        self.coz()

    def _seritten_sec(self, olay):
        w = self.serit.winfo_width()
        bant = (w - 20) / len(self.tarama)
        i = int((olay.x - 10) // bant)
        if 0 <= i < len(self.tarama):
            self.mod.set(self.tarama[i]["mod"])
            self.mod_ciz()

    def mod_ciz(self):
        try:
            mod = min(100, max(29, int(self.mod.get())))
        except (tk.TclError, ValueError):
            return
        secili = sifre.modul_incele(mod)
        durum = "çözülebilir" if secili["cozulebilir"] else f"{len(secili['cakismalar'])} kodda çakışma var"
        self.mod_bilgi.configure(text=f"mod {mod}: {secili['farkli']} / 29 farklı kod, {durum}", foreground=YESIL if secili["cozulebilir"] else KIRMIZI)

        c = self.serit
        c.delete("all")
        w = c.winfo_width()
        bant = (w - 20) / len(self.tarama)
        for i, t in enumerate(self.tarama):
            x = 10 + i * bant
            yuk = 80 * t["farkli"] / 29
            renk = "#1a9e4a" if t["cozulebilir"] else "#b7bcc4"
            c.create_rectangle(x + 1, 88 - yuk, x + bant - 1, 88, fill=renk, outline="")
            if t["mod"] == mod:
                c.create_rectangle(x, 6, x + bant, 89, outline="#1f5fbf", width=2)
            komsu_temiz = any(self.tarama[j]["cozulebilir"] for j in (i - 1, i + 1) if 0 <= j < len(self.tarama))
            if t["cozulebilir"] or (t["mod"] % 10 == 0 and not komsu_temiz):
                c.create_text(x + bant / 2, 100, text=str(t["mod"]), fill=GRI, font=("Segoe UI", 8))

        h = self.harita
        h.delete("all")
        kodlar = sifre.koda_gore(mod)
        sutun = 10
        gen = (h.winfo_width() - 4) / sutun
        boy = 48
        for kalan in range(mod):
            x = 2 + (kalan % sutun) * gen
            y = 2 + (kalan // sutun) * boy
            harfler = kodlar.get(kalan, [])
            dolgu, cizgi = ("white", "#e3e3e3") if not harfler else (("#fde8e6", KIRMIZI) if len(harfler) > 1 else ("#e8f0fd", "#1f5fbf"))
            h.create_rectangle(x + 2, y + 2, x + gen - 2, y + boy - 2, fill=dolgu, outline=cizgi)
            h.create_text(x + 7, y + 10, text=sifre.kod_yaz(kalan, mod), anchor="w", fill=GRI, font=("Consolas", 8))
            if harfler:
                yazi = " ".join(harfler) if len(harfler) <= 4 else "".join(harfler)
                h.create_text(x + 7, y + 30, text=yazi, anchor="w", fill=KIRMIZI if len(harfler) > 1 else "#222", font=("Segoe UI", 9, "bold"))
        h.configure(height=((mod - 1) // sutun + 1) * boy + 6)
