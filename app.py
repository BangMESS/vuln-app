"""vuln-app — aplikasi berbagi foto (media pembelajaran keamanan)."""

import os
import sqlite3
import uuid
from datetime import datetime
from functools import wraps

from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
app.config["UPLOAD_FOLDER"] = os.path.join(os.path.dirname(__file__), "uploads")

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

DB_NAME = os.path.join(os.path.dirname(__file__), "data.db")

app.secret_key = "d8f8e0a2f9c4b6a3d1e7f0c2b8a4d6e9f1a3c5b7d9e2f4a6c8b0d1e3f5a7c9"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_NAME)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_NAME)
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            bio TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS photos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            filename TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            photo_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            body TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (photo_id) REFERENCES photos(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS likes (
            user_id INTEGER NOT NULL,
            photo_id INTEGER NOT NULL,
            PRIMARY KEY (user_id, photo_id)
        );
        """
    )
    db.commit()
    db.close()


def current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    db = get_db()
    return db.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Silakan masuk terlebih dahulu.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def home():
    db = get_db()
    photos = db.execute(
        """
        SELECT photos.*, users.username
        FROM photos JOIN users ON users.id = photos.user_id
        ORDER BY photos.created_at DESC
        """
    ).fetchall()
    return render_template("home.html", photos=photos, user=current_user())


@app.route("/photo/<int:photo_id>")
def photo_detail(photo_id):
    db = get_db()
    photo = db.execute(
        """
        SELECT photos.*, users.username
        FROM photos JOIN users ON users.id = photos.user_id
        WHERE photos.id = ?
        """,
        (photo_id,),
    ).fetchone()
    if not photo:
        abort(404)

    comments = db.execute(
        """
        SELECT comments.*, users.username
        FROM comments JOIN users ON users.id = comments.user_id
        WHERE comments.photo_id = ?
        ORDER BY comments.created_at DESC
        """,
        (photo_id,),
    ).fetchall()
    liked = False
    me = current_user()
    if me:
        liked = bool(
            db.execute(
                "SELECT 1 FROM likes WHERE user_id = ? AND photo_id = ?",
                (me["id"], photo_id),
            ).fetchone()
        )
    likes = db.execute(
        "SELECT COUNT(*) AS c FROM likes WHERE photo_id = ?", (photo_id,)
    ).fetchone()["c"]
    return render_template(
        "photo.html",
        photo=photo,
        comments=comments,
        likes=likes,
        liked=liked,
        user=me,
    )


@app.route("/photo/<int:photo_id>/like", methods=["POST"])
@login_required
def toggle_like(photo_id):
    db = get_db()
    me = current_user()
    db.execute(
        "DELETE FROM likes WHERE user_id = ? AND photo_id = ?",
        (me["id"], photo_id),
    )
    db.execute(
        "INSERT OR IGNORE INTO likes (user_id, photo_id) VALUES (?, ?)",
        (me["id"], photo_id),
    )
    db.commit()
    return redirect(url_for("photo_detail", photo_id=photo_id))


@app.route("/photo/<int:photo_id>/comment", methods=["POST"])
@login_required
def add_comment(photo_id):
    body = request.form.get("body", "")
    me = current_user()
    db = get_db()
    db.execute(
        "INSERT INTO comments (photo_id, user_id, body) VALUES (?, ?, ?)",
        (photo_id, me["id"], body),
    )
    db.commit()
    return redirect(url_for("photo_detail", photo_id=photo_id))


@app.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    me = current_user()
    if request.method == "POST":
        title = request.form.get("title", "")
        description = request.form.get("description", "")
        file = request.files.get("photo")

        if not title or not file or not file.filename:
            flash("Judul dan foto wajib diisi.", "danger")
            return render_template("upload.html", user=me)

        if not allowed_file(file.filename):
            flash("Format file tidak diizinkan.", "danger")
            return render_template("upload.html", user=me)

        filename = secure_filename(file.filename)
        # beri nama unik agar tidak bentrok
        stored = f"{uuid.uuid4().hex}_{filename}"
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], stored))

        db = get_db()
        db.execute(
            "INSERT INTO photos (user_id, title, description, filename) "
            "VALUES (?, ?, ?, ?)",
            (me["id"], title, description, stored),
        )
        db.commit()
        flash("Foto berhasil diunggah.", "success")
        return redirect(url_for("home"))

    return render_template("upload.html", user=me)


@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    from flask import send_from_directory

    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


@app.route("/user/<int:user_id>")
def user_profile(user_id):
    db = get_db()
    profile = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not profile:
        abort(404)
    photos = db.execute(
        "SELECT * FROM photos WHERE user_id = ? ORDER BY created_at DESC",
        (user_id,),
    ).fetchall()
    return render_template("profile.html", profile=profile, photos=photos, user=current_user())


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        bio = request.form.get("bio", "")
        if not username or not password:
            flash("Username dan password wajib diisi.", "danger")
            return render_template("register.html")
        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (username, password, bio) VALUES (?, ?, ?)",
                (username, password, bio),
            )
            db.commit()
            uid = db.execute(
                "SELECT id FROM users WHERE username = ?", (username,)
            ).fetchone()["id"]
            session["user_id"] = uid
            flash("Akun berhasil dibuat.", "success")
            return redirect(url_for("home"))
        except sqlite3.IntegrityError:
            flash("Username sudah dipakai.", "danger")
            return render_template("register.html")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        db = get_db()
        # Tampilkan pesan yang sama untuk user tidak ditemukan vs password salah
        user = db.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        if user and user["password"] == password:
            session["user_id"] = user["id"]
            flash("Selamat datang!", "success")
            return redirect(url_for("home"))
        flash("Username atau password salah.", "danger")
        return render_template("login.html")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Anda telah keluar.", "success")
    return redirect(url_for("home"))


@app.route("/profile/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    me = current_user()
    if request.method == "POST":
        bio = request.form.get("bio", "").strip()
        new_password = request.form.get("password", "")
        db = get_db()
        db.execute("UPDATE users SET bio = ? WHERE id = ?", (bio, me["id"]))
        if new_password:
            db.execute("UPDATE users SET password = ? WHERE id = ?", (new_password, me["id"]))
        db.commit()
        flash("Profil berhasil diperbarui.", "success")
        return redirect(url_for("user_profile", user_id=me["id"]))
    return render_template("edit_profile.html", user=me, profile=me)


@app.route("/search")
def search():
    query = request.args.get("q", "")
    results = []
    if query:
        db = get_db()
        results = db.execute(
            "SELECT * FROM users WHERE username = '" + query + "'"
        ).fetchall()
    return render_template("search.html", query=query, results=results, user=current_user())


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8000, debug=True)
