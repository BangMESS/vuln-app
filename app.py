"""
vuln-app — Aplikasi demo yang SENGAJA rentan (untuk pembelajaran).

PERINGATAN: JANGAN gunakan kode ini di produksi / internet nyata.
Aplikasi ini dibuat hanya untuk latihan memindai kerentanan dengan
ZAP / Semgrep dan memahaminya di DefectDojo.

Kerentanan yang ditanam (sengaja):
  1. SQL Injection          -> fungsi /search
  2. Reflected XSS          -> fungsi /greet
  3. Command Injection       -> fungsi /ping
  4. Hardcoded credentials   -> SECRET_KEY & user/password palsu
  5. Missing security headers -> tidak ada header keamanan di respons
"""

import sqlite3
import subprocess

from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

# KERENTANAN 4: Hardcoded secret key & credential
app.secret_key = "supersecretkey-jangan-dipakai-produksi"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "password123"

# Database sederhana (SQLite) untuk demo SQL injection
DB_NAME = "data.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, "
        "username TEXT, password TEXT)"
    )
    conn.execute(
        "INSERT OR IGNORE INTO users (id, username, password) "
        "VALUES (1, 'admin', 'password123')"
    )
    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/search")
def search():
    q = request.args.get("q", "")
    rows = []
    query_success = False
    error = None

    if q:
        conn = sqlite3.connect(DB_NAME)
        try:
            # KERENTANAN 1: SQL Injection
            # Query disusun dengan f-string langsung dari input user.
            cur = conn.execute(f"SELECT username FROM users WHERE username = '{q}'")
            rows = cur.fetchall()
            query_success = True
        except sqlite3.Error as exc:
            error = f"SQL error: {exc}"
        finally:
            conn.close()

    return render_template(
        "search.html",
        q=q,
        rows=rows,
        query_success=query_success,
        error=error,
    )


@app.route("/greet")
def greet():
    name = request.args.get("name", "")
    # KERENTANAN 2: Reflected XSS
    # Input user diteruskan langsung ke template dan dirender tanpa escaping
    # (menggunakan |safe). Ini membuat payload XSS tereksekusi.
    return render_template("greet.html", name=name)


@app.route("/ping")
def ping():
    host = request.args.get("host", "localhost")
    output = ""
    error = None

    if request.args.get("run") is not None:
        try:
            # KERENTANAN 3: Command Injection
            # Input user diteruskan langsung ke shell (shell=True).
            result = subprocess.run(
                f"ping -n 1 {host}",
                shell=True,
                capture_output=True,
                text=True,
                timeout=10,
            )
            output = result.stdout + result.stderr
        except Exception as exc:  # noqa: BLE001 - demo saja
            error = f"Command error: {exc}"

    return render_template("ping.html", host=host, output=output, error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    message = None
    success = False

    if request.method == "POST":
        u = request.form.get("username", "")
        p = request.form.get("password", "")
        if u == ADMIN_USERNAME and p == ADMIN_PASSWORD:
            success = True
            message = "Login berhasil!"
        else:
            message = "Login gagal: username atau password salah."

    return render_template("login.html", message=message, success=success)


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8000, debug=True)
