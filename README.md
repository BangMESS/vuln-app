# vuln-app

Aplikasi demo **dengan sengaja rentan** (intentionally vulnerable) untuk
pembelajaran alat keamanan **DefectDojo** dan pemindaian ZAP/Semgrep.

> ⚠️ **PERINGATAN:** Jangan deploy/dipakai di produksi. Hanya untuk latihan.

## Cara menjalankan

```bash
pip install -r requirements.txt
python app.py
```

Lalu buka `http://127.0.0.1:8000`.

## UI / UX

Aplikasi ini memakai template + CSS (`static/style.css`) dengan tema gelap
bertema security. Setiap halaman **menampilkan dengan jelas**:

- **Card** per kerentanan di beranda, lengkap dengan label tingkat keparahan.
- **Form** untuk memicu tiap kerentanan (Search, Greet, Ping, Login).
- **Output** hasil: hijau (`✅`) = normal/sukses, merah (`❌`) = error,
  sehingga perbedaan "error vs tidak error" langsung terlihat.
- **Payload contoh** ditampilkan di setiap halaman supaya mudah diuji.

## Kerentanan yang ditanam

| # | Kerentanan | Endpoint | Cara memicu | Tanda error/berhasil |
|---|---|---|---|---|
| 1 | SQL Injection | `/search?q=...` | `' OR '1'='1` | error SQL muncul di kotak merah; hasil di kotak hijau |
| 2 | Reflected XSS | `/greet?name=...` | `<script>alert(1)</script>` | popup muncul = XSS berhasil |
| 3 | Command Injection | `/ping?host=...&run=1` | `127.0.0.1 && whoami` | output perintah tampil / error merah |
| 4 | Hardcoded credentials | `app.py` | `admin` / `password123` | login sukses (hijau) / gagal (merah) |
| 5 | Missing security headers | semua halaman | — | terdeteksi oleh scan ZAP |

## Alur belajar

1. Jalankan aplikasi.
2. Scan dengan OWASP ZAP atau Semgrep → hasilkan `zap.json` / `semgrep.json`.
3. Import hasil scan ke DefectDojo (Asset → Engagement → Import).
4. Pelajari findings yang muncul.
