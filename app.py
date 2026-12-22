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

import os
import sqlite3
import subprocess

from flask import Flask, request, render_template_string, redirect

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
    conn.execute("INSERT OR IGNORE INTO users (id, username, password) "
                 "VALUES (1, 'admin', 'password123')")
    conn.commit()
    conn.close()


# KERENTANAN 5: endpoint ini tidak menambahkan security headers (CSP, dll.)
@app.route("/")
def home():
    return render_template_string(
        """
        <h1>vuln-app</h1>
        <p>Demo aplikasi rentan untuk belajar DefectDojo.</p>
        <ul>
          <li><a href="/search?q=term">Search (SQL Injection)</a></li>
          <li><a href="/greet?name=John">Greet (XSS)</a></li>
          <li><a href="/ping?host=localhost">Ping (Command Injection)</a></li>
          <li><a href="/login">Login (hardcoded)</a></li>
        </ul>
        """
    )


# KERENTANAN 1: SQL Injection
# Query disusun dengan string formatting langsung dari input user.
@app.route("/search")
def search():
    q = request.args.get("q", "")
    conn = sqlite3.connect(DB_NAME)
    # VULN: f-string tanpa parameterize -> SQL Injection
    cur = conn.execute(f"SELECT username FROM users WHERE username = '{q}'")
    rows = cur.fetchall()
    conn.close()
    return render_template_string(
        "<h2>Hasil cari: '{{ q }}'</h2>"
        "<pre>{{ rows }}</pre>",
        q=q,
        rows=rows,
    )


# KERENTANAN 2: Reflected XSS
@app.route("/greet")
def greet():
    name = request.args.get("name", "")
    # VULN: input user dirender tanpa escaping -> XSS
    return render_template_string("<h1>Halo, " + name + "!</h1>")


# KERENTANAN 3: Command Injection
@app.route("/ping")
def ping():
    host = request.args.get("host", "localhost")
    # VULN: masukan user diteruskan langsung ke shell
    result = subprocess.run(
        f"ping -n 1 {host}",
        shell=True,
        capture_output=True,
        text=True,
    )
    return render_template_string(
        "<pre>{{ output }}</pre>",
        output=result.stdout + result.stderr,
    )


# Login dengan hardcoded credential
@app.route("/login")
def login():
    return render_template_string(
        """
        <form method="post" action="/login">
          <input name="username" placeholder="username">
          <input name="password" type="password" placeholder="password">
          <button>Login</button>
        </form>
        """
    )


@app.route("/login", methods=["POST"])
def do_login():
    u = request.form.get("username")
    p = request.form.get("password")
    if u == ADMIN_USERNAME and p == ADMIN_PASSWORD:
        return redirect("/")
    return "Login gagal", 401


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8000, debug=True)
