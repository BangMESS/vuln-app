"""Unit test vuln-app (pytest). Menggunakan DB & folder upload sementara."""
import io
import os
import sqlite3
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import app as app_module


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(app_module, "DB_NAME", str(tmp_path / "test.db"))
    uploads = tmp_path / "uploads"
    uploads.mkdir()
    monkeypatch.setitem(app_module.app.config, "UPLOAD_FOLDER", str(uploads))
    app_module.app.config["TESTING"] = True
    app_module.init_db()
    with app_module.app.test_client() as c:
        yield c


def register(client, username="alice", password="secret", bio="halo"):
    return client.post("/register", data={"username": username, "password": password, "bio": bio})


def login(client, username="alice", password="secret"):
    return client.post("/login", data={"username": username, "password": password})


def upload_photo(client, title="Foto Satu", filename="foto.png", content=b"\x89PNG\r\n"):
    data = {
        "title": title,
        "description": "deskripsi",
        "photo": (io.BytesIO(content), filename),
    }
    return client.post("/upload", data=data, content_type="multipart/form-data")


def test_home_kosong(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"Belum ada foto" in r.data


def test_register_login_logout(client):
    assert register(client).status_code == 302
    r = client.get("/")
    assert b"Keluar (alice)" in r.data
    assert client.get("/logout").status_code == 302
    r = client.get("/")
    assert b"Masuk" in r.data
    assert login(client).status_code == 302
    r = client.get("/")
    assert b"Keluar (alice)" in r.data


def test_register_field_kosong(client):
    r = client.post("/register", data={"username": "", "password": ""})
    assert r.status_code == 200
    assert b"wajib diisi" in r.data


def test_register_duplikat(client):
    register(client)
    client.get("/logout")
    r = register(client)
    assert r.status_code == 200
    assert b"sudah dipakai" in r.data


def test_login_salah(client):
    register(client)
    client.get("/logout")
    r = login(client, "alice", "salah")
    assert r.status_code == 200
    assert b"salah" in r.data


def test_halaman_perlu_login(client):
    r = client.get("/upload")
    assert r.status_code == 302
    assert "/login" in r.headers["Location"]
    r = client.get("/profile/edit")
    assert r.status_code == 302
    assert "/login" in r.headers["Location"]


def test_profil_dan_edit(client):
    register(client)
    r = client.get("/user/1")
    assert r.status_code == 200
    assert b"Edit Profil" in r.data
    assert client.get("/user/999").status_code == 404

    r = client.get("/profile/edit")
    assert r.status_code == 200

    r = client.post(
        "/profile/edit",
        data={"bio": "bio baru", "password": "newpass"},
        follow_redirects=True,
    )
    assert r.status_code == 200
    assert b"bio baru" in r.data

    client.get("/logout")
    assert login(client, "alice", "newpass").status_code == 302


def test_profil_orang_lain_tanpa_tombol_edit(client):
    register(client, "alice")
    client.get("/logout")
    register(client, "bob")
    r = client.get("/user/1")
    assert r.status_code == 200
    assert b"Edit Profil" not in r.data


def test_upload_dan_detail(client):
    register(client)
    assert upload_photo(client).status_code == 302
    r = client.get("/")
    assert b"Foto Satu" in r.data
    r = client.get("/photo/1")
    assert r.status_code == 200
    assert b"Foto Satu" in r.data
    assert client.get("/photo/999").status_code == 404


def test_upload_validasi(client):
    register(client)
    r = client.post("/upload", data={"title": ""}, content_type="multipart/form-data")
    assert r.status_code == 200
    assert b"wajib diisi" in r.data
    r = upload_photo(client, filename="skrip.exe")
    assert r.status_code == 200
    assert b"tidak diizinkan" in r.data


def test_like_dan_komentar(client):
    register(client)
    upload_photo(client)
    assert client.post("/photo/1/like").status_code == 302
    assert client.post("/photo/1/comment", data={"body": "keren"}).status_code == 302
    r = client.get("/photo/1")
    assert b"keren" in r.data


def test_file_terunggah_bisa_diakses(client):
    register(client)
    upload_photo(client)
    con = sqlite3.connect(app_module.DB_NAME)
    stored = con.execute("SELECT filename FROM photos").fetchone()[0]
    con.close()
    r = client.get("/uploads/" + stored)
    assert r.status_code == 200


def test_search(client):
    register(client)
    r = client.get("/search?q=alice")
    assert r.status_code == 200
    assert b"alice" in r.data
    assert client.get("/search").status_code == 200


def test_allowed_file():
    assert app_module.allowed_file("foto.png")
    assert app_module.allowed_file("FOTO.JPG")
    assert not app_module.allowed_file("skrip.exe")
    assert not app_module.allowed_file("tanpaext")
