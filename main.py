import queue
import threading
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

from germain import VeriKumesi
from sayfalar.ana_panel import AnaPanel
from sayfalar.arastirma import Arastirma
from sayfalar.ayiklama import Ayiklama
from sayfalar.grafikler import Grafikler
from sayfalar.performans import Performans
from sayfalar.sayi_analizi import SayiAnalizi
from sayfalar.sifreleme import Sifreleme
from sayfalar.veri_tablosu import VeriTablosu


class Uygulama(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Germain Lab")
        self.geometry("1240x820")
        self.minsize(1040, 680)
        for ad in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
            tkfont.nametofont(ad).configure(family="Segoe UI", size=10)
        stil = ttk.Style(self)
        if "vista" in stil.theme_names():
            stil.theme_use("vista")
        stil.configure("Baslik.TLabel", font=("Segoe UI", 18, "bold"))
        stil.configure("Soluk.TLabel", foreground="#666666")
        stil.configure("Deger.TLabel", font=("Segoe UI", 17, "bold"))
        stil.configure("DegerKucuk.TLabel", font=("Segoe UI", 10, "bold"))
        stil.configure("Treeview", rowheight=24)
        stil.configure("TNotebook.Tab", padding=(14, 6))

        self.veri = None
        self.son_olcum = None
        self.kuyruk = queue.Queue()

        self.defter = ttk.Notebook(self)
        self.defter.pack(fill="both", expand=True, padx=8, pady=8)
        self.sayfalar = {}
        for ad, sinif in [
            ("Ana Panel", AnaPanel),
            ("Sayı Analizi", SayiAnalizi),
            ("Şifreleme", Sifreleme),
            ("Ayıklama", Ayiklama),
            ("Veri Tablosu", VeriTablosu),
            ("Grafikler", Grafikler),
            ("Performans", Performans),
            ("Araştırma", Arastirma),
        ]:
            sayfa = sinif(self.defter, self)
            self.defter.add(sayfa, text=ad)
            self.sayfalar[ad] = sayfa

        self.sayfalar["Ana Panel"].hesapla()

    def hesapla(self, n, algoritma):
        def calis():
            try:
                self.kuyruk.put(VeriKumesi(n, algoritma))
            except Exception as e:
                self.kuyruk.put(e)

        threading.Thread(target=calis, daemon=True).start()
        self.after(50, self._bekle)

    def _bekle(self):
        try:
            sonuc = self.kuyruk.get_nowait()
        except queue.Empty:
            self.after(50, self._bekle)
            return
        if isinstance(sonuc, Exception):
            self.sayfalar["Ana Panel"].hata(str(sonuc))
            return
        self.veri = sonuc
        for sayfa in self.sayfalar.values():
            if hasattr(sayfa, "yenile"):
                sayfa.yenile()

    def olcum_geldi(self, rapor):
        self.son_olcum = rapor
        self.sayfalar["Performans"].yenile()
        self.sayfalar["Araştırma"].yenile()

    def analiz_ac(self, sayi_yazisi):
        self.defter.select(self.sayfalar["Sayı Analizi"])
        self.sayfalar["Sayı Analizi"].analiz_et(str(sayi_yazisi))


if __name__ == "__main__":
    Uygulama().mainloop()
