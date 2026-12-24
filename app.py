import os, sqlite3
import requests
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-before-deployment")
DB = "mutara.db"
UPLOAD_FOLDER = os.path.join("static", "uploads")
ALLOWED = {"png", "jpg", "jpeg", "gif", "webp"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

TEXT = {
    "rw": {
        "site": "MUTARA", "home": "Ahabanza", "latest": "Amakuru agezweho",
        "politics": "Politiki", "sports": "Imikino", "business": "Ubukungu",
        "technology": "Ikoranabuhanga", "entertainment": "Imyidagaduro",
        "search": "Shakisha amakuru...", "search_btn": "Shakisha",
        "read_more": "Soma birambuye", "admin": "Ubuyobozi", "login": "Injira",
        "logout": "Sohoka", "username": "Izina ukoresha", "password": "Ijambo ry'ibanga",
        "dashboard": "Imiyoborere", "add_article": "Ongeraho inkuru",
        "title": "Umutwe w'inkuru", "category": "Icyiciro", "image": "Ifoto",
        "content": "Inkuru yose", "save": "Bika", "edit": "Hindura",
        "delete": "Siba", "no_articles": "Nta nkuru iraboneka.",
        "footer": "Uburenganzira bwose burabitswe.", "back": "Subira inyuma",
        "login_error": "Izina cyangwa ijambo ry'ibanga si byo."
    },
    "en": {
        "site": "MUTARA", "home": "Home", "latest": "Latest News",
        "politics": "Politics", "sports": "Sports", "business": "Business",
        "technology": "Technology", "entertainment": "Entertainment",
        "search": "Search news...", "search_btn": "Search",
        "read_more": "Read more", "admin": "Admin", "login": "Login",
        "logout": "Logout", "username": "Username", "password": "Password",
        "dashboard": "Dashboard", "add_article": "Add article",
        "title": "Article title", "category": "Category", "image": "Image",
        "content": "Article content", "save": "Save", "edit": "Edit",
        "delete": "Delete", "no_articles": "No articles available.",
        "footer": "All rights reserved.", "back": "Go back",
        "login_error": "Incorrect username or password."
    },
    "fr": {
        "site": "MUTARA", "home": "Accueil", "latest": "Dernières nouvelles",
        "politics": "Politique", "sports": "Sports", "business": "Économie",
        "technology": "Technologie", "entertainment": "Divertissement",
        "search": "Rechercher des actualités...", "search_btn": "Rechercher",
        "read_more": "Lire la suite", "admin": "Administration", "login": "Connexion",
        "logout": "Déconnexion", "username": "Nom d'utilisateur", "password": "Mot de passe",
        "dashboard": "Tableau de bord", "add_article": "Ajouter un article",
        "title": "Titre de l'article", "category": "Catégorie", "image": "Image",
        "content": "Contenu de l'article", "save": "Enregistrer", "edit": "Modifier",
        "delete": "Supprimer", "no_articles": "Aucun article disponible.",
        "footer": "Tous droits réservés.", "back": "Retour",
        "login_error": "Nom d'utilisateur ou mot de passe incorrect."
    }
}
CATEGORIES = ["politics", "sports", "business", "technology", "entertainment"]

def tr(key):
    lang = session.get("lang", "rw")
    return TEXT.get(lang, TEXT["rw"]).get(key, key)

@app.context_processor
def inject_globals():
    return {"t": tr, "lang": session.get("lang", "rw"), "categories": CATEGORIES}

def connect():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, category TEXT NOT NULL,
            content TEXT NOT NULL, image TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        db.execute("""CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL, password TEXT NOT NULL)""")
        if not db.execute("SELECT id FROM admins WHERE username='admin'").fetchone():
            db.execute("INSERT INTO admins(username,password) VALUES(?,?)",
                       ("admin", "ChangeMe123!"))

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/language/<code>")
def set_language(code):
    if code in TEXT:
        session["lang"] = code
    return redirect(request.referrer or url_for("home"))

@app.route("/")
def home():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    sql, params = "SELECT * FROM articles WHERE 1=1", []
    if q:
        sql += " AND (title LIKE ? OR content LIKE ?)"
        params += [f"%{q}%", f"%{q}%"]
    if category in CATEGORIES:
        sql += " AND category=?"
        params.append(category)
    sql += " ORDER BY created_at DESC"
    with connect() as db:
        articles = db.execute(sql, params).fetchall()
    return render_template("index.html", articles=articles, q=q, selected=category)

@app.route("/article/<int:article_id>")
def article(article_id):
    with connect() as db:
        item = db.execute("SELECT * FROM articles WHERE id=?", (article_id,)).fetchone()
    if not item: abort(404)
    return render_template("article.html", article=item)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        with connect() as db:
            admin = db.execute("SELECT * FROM admins WHERE username=? AND password=?",
                               (username, password)).fetchone()
        if admin:
            session["admin"] = username
            return redirect(url_for("dashboard"))
        flash(tr("login_error"))
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect(url_for("home"))

@app.route("/admin")
@admin_required
def dashboard():
    with connect() as db:
        articles = db.execute("SELECT * FROM articles ORDER BY created_at DESC").fetchall()
    return render_template("admin.html", articles=articles)

@app.route("/admin/add", methods=["GET", "POST"])
@app.route("/admin/edit/<int:article_id>", methods=["GET", "POST"])
@admin_required
def article_form(article_id=None):
    item = None
    if article_id:
        with connect() as db:
            item = db.execute("SELECT * FROM articles WHERE id=?", (article_id,)).fetchone()
        if not item: abort(404)
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "technology")
        content = request.form.get("content", "").strip()
        image_name = item["image"] if item else ""
        upload = request.files.get("image")
        if upload and upload.filename:
            ext = upload.filename.rsplit(".", 1)[-1].lower()
            if ext in ALLOWED:
                os.makedirs(UPLOAD_FOLDER, exist_ok=True)
                image_name = secure_filename(upload.filename)
                upload.save(os.path.join(UPLOAD_FOLDER, image_name))
        if title and content and category in CATEGORIES:
            with connect() as db:
                if item:
                    db.execute("UPDATE articles SET title=?,category=?,content=?,image=? WHERE id=?",
                               (title, category, content, image_name, article_id))
                else:
                    db.execute("INSERT INTO articles(title,category,content,image) VALUES(?,?,?,?)",
                               (title, category, content, image_name))
            return redirect(url_for("dashboard"))
    return render_template("article_form.html", article=item)

@app.route("/admin/delete/<int:article_id>", methods=["POST"])
@admin_required
def delete_article(article_id):
    with connect() as db:
        db.execute("DELETE FROM articles WHERE id=?", (article_id,))
    return redirect(url_for("dashboard"))


@app.route("/api/mutara-ai", methods=["POST"])
def mutara_ai():
    data = request.get_json(silent=True) or {}
    messages = data.get("messages", [])
    if not isinstance(messages, list) or not messages:
        return {"error": "Andika ubutumwa ubanze."}, 400

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return {"error": "Mutara AI ntirashyirwaho API key. Shyiraho GROQ_API_KEY muri terminal mbere yo gutangiza website."}, 503

    lang = session.get("lang", "rw")
    language_names = {"rw": "Kinyarwanda", "en": "English", "fr": "French"}
    safe_messages = []
    for item in messages[-12:]:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = item.get("content")
        if role in ("user", "assistant") and isinstance(content, str):
            safe_messages.append({"role": role, "content": content[:4000]})

    if not safe_messages:
        return {"error": "Ubutumwa ntibwemewe."}, 400

    payload = {
        "model": os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile"),
        "messages": [
            {"role": "system", "content": (
                "You are Mutara AI, the helpful assistant inside the MUTARA News website. "
                "Reply in " + language_names.get(lang, "Kinyarwanda") +
                ". Be clear, friendly, and concise. Do not claim to have live news access "
                "unless the user provides the information."
            )}
        ] + safe_messages,
        "temperature": 0.7,
        "max_tokens": 900
    }
    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json=payload, timeout=45
        )
        response.raise_for_status()
        answer = response.json()["choices"][0]["message"]["content"]
        return {"reply": answer}
    except requests.RequestException:
        return {"error": "Mutara AI ntishoboye kugera kuri serivisi yayo ubu. Ongera ugerageze."}, 502
    except (KeyError, IndexError, ValueError):
        return {"error": "Habaye ikibazo mu gusoma igisubizo cya AI."}, 502

@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404

if __name__ == "__main__":
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    init_db()
    app.run(debug=True)
