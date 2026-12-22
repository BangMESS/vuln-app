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

## Kerentanan yang ditanam

| # | Kerentanan | Endpoint | Penjelasan |
|---|---|---|---|
| 1 | SQL Injection | `/search` | Query disusun pakai f-string tanpa parameterize |
| 2 | Reflected XSS | `/greet` | Input dirender tanpa escaping |
| 3 | Command Injection | `/ping` | Input diteruskan ke `shell=True` |
| 4 | Hardcoded credentials | `app.py` | `SECRET_KEY` + user/password palsu |
| 5 | Missing security headers | semua | Tidak ada CSP / X-Frame-Options dll. |

## Alur belajar

1. Jalankan aplikasi.
2. Scan dengan OWASP ZAP atau Semgrep → hasilkan `zap.json` / `semgrep.json`.
3. Import hasil scan ke DefectDojo (Asset → Engagement → Import).
4. Pelajari findings yang muncul.
