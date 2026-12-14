#!/usr/bin/env python3
"""
Lihat tool mana yang sudah terpasang dan cara memasang sisanya.
Skrip ini tidak memasang apa pun.

  python3 cek_tools.py
"""
import importlib.util
import os
import shutil

TOOLS = [  # (perintah, guna, cara pasang)
    ("sherlock", "cek username", "pipx install sherlock-project"),
    ("maigret", "cek username, 3.000+ situs", "pipx install maigret"),
    ("tookie-osint", "cek username (alternatif)", "lihat github.com/Alfredredbird/tookie-osint"),
    ("socialscan", "cek username/email di 8 platform", "pipx install socialscan"),
    ("holehe", "email Anda terdaftar di situs mana", "pipx install holehe"),
    ("ghunt", "jejak publik akun Google Anda", "pipx install ghunt"),
    ("instaloader", "arsip akun Instagram Anda", "pipx install instaloader"),
    ("exiftool", "metadata foto paling lengkap", "sudo apt install libimage-exiftool-perl"),
    ("mat2", "hapus metadata file", "sudo apt install mat2"),
    ("pdftotext", "baca isi PDF", "sudo apt install poppler-utils"),
    ("uv", "wajib untuk geo-sleuth", "pipx install uv"),
    ("kitty", "tampilkan foto di terminal", "sudo apt install kitty"),
]
PUSTAKA = [("requests", "requests"), ("bs4", "beautifulsoup4"), ("PIL", "pillow")]
KUNCI = [("HIBP_API_KEY", "cek kebocoran email")]


def main():
    def baris(ada, nama, guna, pasang):
        print(f"[{'ada  ' if ada else 'BELUM'}] {nama:15} {guna}" + ("" if ada else f"\n{'':8}-> {pasang}"))
    print("Pustaka Python (wajib)")
    for m, p in PUSTAKA:
        baris(importlib.util.find_spec(m), p, "", f"pip install {p}")
    print("\nTool (opsional, kecuali disebut wajib)")
    for t, g, p in TOOLS:
        baris(shutil.which(t), t, g, p)
    print("\nAPI key (opsional)")
    for k, g in KUNCI:
        baris(os.getenv(k), k, g, f"export {k}=...")


if __name__ == "__main__":
    main()
