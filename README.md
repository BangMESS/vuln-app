# vuln-app — PhotoShare

Aplikasi web **berbagi foto** (mini-instagram) yang dibangun dengan Flask.
Dibuat sebagai **media pembelajaran keamanan aplikasi web**: aplikasi ini
dirancang agar dapat dipindai dengan alat seperti OWASP ZAP dan Semgrep,
lalu hasilnya diimport ke **DefectDojo** untuk dianalisis.

> ⚠️ Aplikasi ini memiliki beberapa bug yang disengaja untuk tujuan belajar.
> Jangan digunakan di produksi.

## Fitur

- 📷 **Unggah foto** (gambar) dengan judul dan deskripsi.
- 🏠 **Feed publik** — semua foto bisa dilihat siapa pun tanpa login.
- 🖼️ **Halaman detail foto** — melihat foto, jumlah suka, dan komentar.
- 💬 **Komentar** pada setiap foto (perlu login).
- ❤️ **Suka / batal suka** (perlu login).
- 👤 **Profil pengguna** — daftar foto milik user.
- 🔍 **Pencarian pengguna** berdasarkan username.
- 🔐 **Registrasi & login** sederhana.

## Cara menjalankan

```bash
pip install -r requirements.txt
python app.py
```

Lalu buka `http://127.0.0.1:8000`.

## Cara pakai

1. Buka beranda — semua foto tampil.
2. Daftar akun baru → login.
3. Unggah foto → muncul di feed.
4. Buka detail foto → suka & komentar.
5. Cari pengguna dari menu "Cari".

## Catatan untuk pembelajar

- Aplikasi ini adalah target yang bagus untuk **ZAP** (scan otomatis) dan
  **Semgrep** (static analysis).
- Setelah scan, import hasilnya ke **DefectDojo** untuk melihat, mengelompokkan,
  dan mengelola temuan.
- Coba pahami **mengapa** setiap bug bisa terjadi dan bagaimana perbaikannya.
