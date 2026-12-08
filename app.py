# -*- coding: utf-8 -*-
"""
Created on Tue Dec  8 15:50:35 2026

@author: mhugu
"""


import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# Veritabanı bağlantısı
conn = sqlite3.connect("urunler.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS urunler (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ad TEXT NOT NULL,
    fiyat REAL NOT NULL,
    stok INTEGER NOT NULL
)
""")
conn.commit()


# Ana pencere
pencere = tk.Tk()
pencere.title("Akıllı Ürün Takip Sistemi")
pencere.geometry("850x600")
pencere.configure(bg="#eef2f7")


# Başlık
baslik = tk.Label(
    pencere,
    text="AKILLI ÜRÜN TAKİP SİSTEMİ",
    font=("Arial", 20, "bold"),
    bg="#183153",
    fg="white",
    pady=18
)
baslik.pack(fill="x")


# Ürün giriş alanı
form = tk.Frame(pencere, bg="#eef2f7", pady=15)
form.pack()

tk.Label(form, text="Ürün Adı:", bg="#eef2f7").grid(row=0, column=0, padx=5)
ad_giris = tk.Entry(form, width=20)
ad_giris.grid(row=0, column=1, padx=5)

tk.Label(form, text="Fiyat (TL):", bg="#eef2f7").grid(row=0, column=2, padx=5)
fiyat_giris = tk.Entry(form, width=12)
fiyat_giris.grid(row=0, column=3, padx=5)

tk.Label(form, text="Stok:", bg="#eef2f7").grid(row=0, column=4, padx=5)
stok_giris = tk.Entry(form, width=10)
stok_giris.grid(row=0, column=5, padx=5)


# Ürün tablosu
tablo = ttk.Treeview(
    pencere,
    columns=("ID", "Ad", "Fiyat", "Stok"),
    show="headings",
    height=15
)

tablo.heading("ID", text="Ürün No")
tablo.heading("Ad", text="Ürün Adı")
tablo.heading("Fiyat", text="Fiyat (TL)")
tablo.heading("Stok", text="Stok Miktarı")

tablo.column("ID", width=80, anchor="center")
tablo.column("Ad", width=300)
tablo.column("Fiyat", width=150, anchor="center")
tablo.column("Stok", width=150, anchor="center")

tablo.pack(padx=20, pady=10, fill="both", expand=True)


# Ürünleri listeleme
def urunleri_listele(arama=""):
    for satir in tablo.get_children():
        tablo.delete(satir)

    cursor.execute(
        "SELECT * FROM urunler WHERE ad LIKE ? ORDER BY id DESC",
        ('%' + arama + '%',)
    )

    for urun in cursor.fetchall():
        tablo.insert("", "end", values=urun)

    toplam = cursor.execute(
        "SELECT COUNT(*) FROM urunler"
    ).fetchone()[0]

    kritik = cursor.execute(
        "SELECT COUNT(*) FROM urunler WHERE stok <= 5"
    ).fetchone()[0]

    bilgi.config(
        text=f"Toplam ürün: {toplam}     |     Kritik stoktaki ürün: {kritik}"
    )


# Ürün ekleme
def urun_ekle():
    ad = ad_giris.get().strip()

    try:
        fiyat = float(fiyat_giris.get())
        stok = int(stok_giris.get())

        if not ad:
            messagebox.showwarning("Uyarı", "Ürün adı giriniz.")
            return

        if fiyat < 0 or stok < 0:
            messagebox.showwarning(
                "Uyarı", "Fiyat ve stok negatif olamaz."
            )
            return

        cursor.execute(
            "INSERT INTO urunler (ad, fiyat, stok) VALUES (?, ?, ?)",
            (ad, fiyat, stok)
        )
        conn.commit()

        ad_giris.delete(0, tk.END)
        fiyat_giris.delete(0, tk.END)
        stok_giris.delete(0, tk.END)

        urunleri_listele()
        messagebox.showinfo("Başarılı", "Ürün eklendi.")

    except ValueError:
        messagebox.showerror(
            "Hata", "Fiyat ve stok alanlarına geçerli sayılar giriniz."
        )


# Ürün silme
def urun_sil():
    secim = tablo.selection()

    if not secim:
        messagebox.showwarning("Uyarı", "Silmek için ürün seçiniz.")
        return

    cevap = messagebox.askyesno(
        "Onay", "Seçilen ürünü silmek istiyor musunuz?"
    )

    if cevap:
        urun_id = tablo.item(secim[0])["values"][0]

        cursor.execute(
            "DELETE FROM urunler WHERE id = ?", (urun_id,)
        )
        conn.commit()
        urunleri_listele()


# Arama
def urun_ara():
    urunleri_listele(arama_giris.get().strip())


# Arama alanı
arama_frame = tk.Frame(pencere, bg="#eef2f7")
arama_frame.pack(pady=5)

tk.Label(
    arama_frame, text="Ürün Ara:",
    bg="#eef2f7"
).pack(side="left", padx=5)

arama_giris = tk.Entry(arama_frame, width=30)
arama_giris.pack(side="left", padx=5)

tk.Button(
    arama_frame,
    text="ARA",
    command=urun_ara,
    bg="#2878b5",
    fg="white",
    width=12
).pack(side="left", padx=5)


# İşlem butonları
buton_frame = tk.Frame(pencere, bg="#eef2f7")
buton_frame.pack(pady=10)

tk.Button(
    buton_frame,
    text="ÜRÜN EKLE",
    command=urun_ekle,
    bg="#218838",
    fg="white",
    width=18,
    pady=8
).pack(side="left", padx=10)

tk.Button(
    buton_frame,
    text="ÜRÜN SİL",
    command=urun_sil,
    bg="#c0392b",
    fg="white",
    width=18,
    pady=8
).pack(side="left", padx=10)

tk.Button(
    buton_frame,
    text="TÜMÜNÜ LİSTELE",
    command=lambda: urunleri_listele(),
    bg="#34495e",
    fg="white",
    width=18,
    pady=8
).pack(side="left", padx=10)


# Bilgi alanı
bilgi = tk.Label(
    pencere,
    text="",
    font=("Arial", 11, "bold"),
    bg="#eef2f7",
    fg="#183153"
)
bilgi.pack(pady=12)


# Programı başlat
urunleri_listele()
pencere.mainloop()

conn.close()
