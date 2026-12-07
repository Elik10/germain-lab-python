import tkinter as tk
from tkinter import ttk

YESIL = "#1a7f37"
KIRMIZI = "#c0392b"
GRI = "#666666"
MAVI = "#1f5fbf"


def baslik(ust, yazi, aciklama=None):
    ttk.Label(ust, text=yazi, style="Baslik.TLabel").pack(anchor="w")
    if aciklama:
        ttk.Label(ust, text=aciklama, style="Soluk.TLabel", wraplength=1050, justify="left").pack(anchor="w", pady=(2, 12))


def metin_kutusu(ust, yukseklik=10, kaydirma=True):
    cerceve = ttk.Frame(ust)
    metin = tk.Text(cerceve, height=yukseklik, wrap="word", relief="solid", borderwidth=1, padx=10, pady=8, font=("Segoe UI", 10))
    if kaydirma:
        cubuk = ttk.Scrollbar(cerceve, command=metin.yview)
        metin.configure(yscrollcommand=cubuk.set)
        cubuk.pack(side="right", fill="y")
    metin.pack(side="left", fill="both", expand=True)
    metin.tag_configure("kalin", font=("Segoe UI", 10, "bold"))
    metin.tag_configure("buyuk", font=("Segoe UI", 12, "bold"))
    metin.tag_configure("baslik", font=("Segoe UI", 13, "bold"), spacing1=14, spacing3=4)
    metin.tag_configure("formul", font=("Consolas", 10), background="#eef1f5")
    metin.tag_configure("soluk", foreground=GRI)
    metin.tag_configure("yesil", foreground=YESIL, font=("Segoe UI", 10, "bold"))
    metin.tag_configure("kirmizi", foreground=KIRMIZI, font=("Segoe UI", 10, "bold"))
    metin.tag_configure("mavi", foreground=MAVI, font=("Consolas", 10, "bold"))
    metin.configure(state="disabled")
    return cerceve, metin


def metni_yaz(metin, parcalar):
    metin.configure(state="normal")
    metin.delete("1.0", "end")
    for parca in parcalar:
        if isinstance(parca, str):
            metin.insert("end", parca)
        else:
            metin.insert("end", *parca)
    metin.configure(state="disabled")


def tablo(ust, kolonlar, yukseklik=12):
    cerceve = ttk.Frame(ust)
    agac = ttk.Treeview(cerceve, columns=[k[0] for k in kolonlar], show="headings", height=yukseklik)
    for kimlik, yazi, genislik, hiza in kolonlar:
        agac.heading(kimlik, text=yazi, anchor=hiza)
        agac.column(kimlik, width=genislik, anchor=hiza)
    cubuk = ttk.Scrollbar(cerceve, command=agac.yview)
    agac.configure(yscrollcommand=cubuk.set)
    cubuk.pack(side="right", fill="y")
    agac.pack(side="left", fill="both", expand=True)
    agac.tag_configure("vurgu", background="#fff4cc")
    return cerceve, agac


class KaydirmaliSayfa(ttk.Frame):
    def __init__(self, ust):
        super().__init__(ust)
        self.tuval = tk.Canvas(self, highlightthickness=0, borderwidth=0)
        cubuk = ttk.Scrollbar(self, command=self.tuval.yview)
        self.tuval.configure(yscrollcommand=cubuk.set)
        cubuk.pack(side="right", fill="y")
        self.tuval.pack(side="left", fill="both", expand=True)
        self.ic = ttk.Frame(self.tuval, padding=16)
        pencere = self.tuval.create_window(0, 0, window=self.ic, anchor="nw")
        self.ic.bind("<Configure>", lambda e: self.tuval.configure(scrollregion=self.tuval.bbox("all")))
        self.tuval.bind("<Configure>", lambda e: self.tuval.itemconfigure(pencere, width=e.width))
        self.tuval.bind("<Enter>", lambda e: self.tuval.bind_all("<MouseWheel>", self._tekerlek))
        self.tuval.bind("<Leave>", lambda e: self.tuval.unbind_all("<MouseWheel>"))

    def _tekerlek(self, olay):
        if isinstance(olay.widget, (tk.Text, ttk.Treeview)) or str(olay.widget).endswith("listbox"):
            return
        self.tuval.yview_scroll(-1 * (olay.delta // 120), "units")
