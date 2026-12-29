import io
import json
import os
import sqlite3
import secrets
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from threading import Lock

import requests
from dotenv import load_dotenv
from flask import Flask, abort, flash, g, jsonify, redirect, render_template, request, session, url_for
from sarvamai import SarvamAI
from werkzeug.security import check_password_hash, generate_password_hash

import pages
import talk
from schemes import SCHEMES

load_dotenv(override=True)
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
API = "https://api.sarvam.ai"




DATABASE = os.path.join(os.path.dirname(__file__), "claimright_users.db")

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

@app.teardown_appcontext
def close_db(_error=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()

def init_db():
    with sqlite3.connect(DATABASE) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE COLLATE NOCASE, password_hash TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")
        conn.execute("CREATE TABLE IF NOT EXISTS saved_schemes (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, scheme_id TEXT NOT NULL, saved_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(user_id, scheme_id))")

@app.context_processor
def inject_user():
    user = None
    if session.get("user_id"):
        user = db().execute("SELECT id, name, email FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    saved_ids = set()
    if user:
        saved_ids = {row[0] for row in db().execute("SELECT scheme_id FROM saved_schemes WHERE user_id = ?", (user["id"],)).fetchall()}
    return {"current_user": user, "saved_ids": saved_ids}

def safe_next(value):
    return value if value and value.startswith("/") and not value.startswith("//") else url_for("my_schemes")

@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("my_schemes"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()[:100]
        email = request.form.get("email", "").strip().lower()[:254]
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if not name or "@" not in email or len(password) < 8:
            flash("Enter a name, valid email and password with at least 8 characters.", "error")
        elif password != confirm:
            flash("Passwords do not match.", "error")
        else:
            try:
                cur = db().execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)", (name, email, generate_password_hash(password)))
                db().commit()
                session.clear(); session["user_id"] = cur.lastrowid
                flash("Your account is ready. You can now save schemes.", "success")
                return redirect(url_for("my_schemes"))
            except sqlite3.IntegrityError:
                flash("An account with this email already exists. Please log in.", "error")
    return page("auth.html", mode="register")

@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("my_schemes"))
    target = safe_next(request.args.get("next") or request.form.get("next"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = db().execute("SELECT id,password_hash FROM users WHERE email = ?", (email,)).fetchone()
        if not user or not check_password_hash(user["password_hash"], password):
            flash("Email or password is incorrect.", "error")
        else:
            session.clear(); session["user_id"] = user["id"]
            return redirect(target)
    return page("auth.html", mode="login", next_url=target)

@app.post("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("home"))

@app.post("/save-scheme/<sid>")
def save_scheme(sid):
    scheme = find(sid)
    if not scheme:
        abort(404)
    if not session.get("user_id"):
        return redirect(url_for("login", next=url_for("detail", sid=sid)))
    db().execute("INSERT OR IGNORE INTO saved_schemes(user_id,scheme_id) VALUES(?,?)", (session["user_id"], sid))
    db().commit()
    flash("Scheme saved to My Schemes.", "success")
    return redirect(request.referrer if request.referrer and request.referrer.startswith(request.host_url) else url_for("detail", sid=sid))

@app.post("/unsave-scheme/<sid>")
def unsave_scheme(sid):
    if not session.get("user_id"):
        return redirect(url_for("login"))
    db().execute("DELETE FROM saved_schemes WHERE user_id=? AND scheme_id=?", (session["user_id"], sid))
    db().commit()
    flash("Scheme removed from My Schemes.", "success")
    return redirect(request.referrer if request.referrer and request.referrer.startswith(request.host_url) else url_for("my_schemes"))

@app.get("/my-schemes")
def my_schemes():
    if not session.get("user_id"):
        return redirect(url_for("login", next=url_for("my_schemes")))
    rows = db().execute("SELECT scheme_id FROM saved_schemes WHERE user_id=? ORDER BY saved_at DESC", (session["user_id"],)).fetchall()
    saved = [find(row["scheme_id"]) for row in rows]
    return page("my_schemes.html", saved=[x for x in saved if x])

def is_saved(sid):
    if not session.get("user_id"):
        return False
    return db().execute("SELECT 1 FROM saved_schemes WHERE user_id=? AND scheme_id=?", (session["user_id"], sid)).fetchone() is not None


init_db()

def sarvam_client():
    key = os.getenv("SARVAM_API_KEY", "").strip()
    if not key:
        raise RuntimeError("SARVAM_API_KEY is missing. Add it to your .env file.")
    return SarvamAI(api_subscription_key=key)


def sarvam(path, **kwargs):
    r = requests.post(API + path, timeout=45,
                      headers={"api-subscription-key": os.getenv("SARVAM_API_KEY", "")}, **kwargs)
    if not r.ok:
        print(r.status_code, r.text)
    r.raise_for_status()
    return r.json()


def chat(system, user, max_tokens):
    result = sarvam("/v1/chat/completions", json={
        "model": "sarvam-105b", "temperature": 0, "reasoning_effort": None, "max_tokens": max_tokens,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]})
    return result["choices"][0]["message"].get("content") or ""


SUPPORTED_UI_LANGUAGES = {"en": "en-IN", "ta": "ta-IN", "hi": "hi-IN"}
CACHE_FILE = os.path.join(os.path.dirname(__file__), "translations.json")
CACHE_LOCK = Lock()
try:
    with open(CACHE_FILE, encoding="utf-8") as fh:
        CACHE = json.load(fh)
except (OSError, ValueError):
    CACHE = {}


def normalize_ui_language(value):
    return value if value in SUPPORTED_UI_LANGUAGES else "ta"


def translate(text, target="ta", source="en"):
    target_code = SUPPORTED_UI_LANGUAGES[normalize_ui_language(target)]
    source_code = {"en": "en-IN", "ta": "ta-IN", "hi": "hi-IN"}.get(source, "en-IN")
    return sarvam("/translate", json={
        "input": text, "source_language_code": source_code,
        "target_language_code": target_code, "model": "sarvam-translate:v1"})["translated_text"]


def to_language(text, target, source="en"):
    cache_key = f"{source}::{target}::{text}"
    with CACHE_LOCK:
        cached = CACHE.get(cache_key)
    if cached is not None:
        return cached
    try:
        translated = translate(text, target, source)
    except (requests.RequestException, KeyError, RuntimeError):
        return text
    with CACHE_LOCK:
        CACHE[cache_key] = translated
        try:
            with open(CACHE_FILE, "w", encoding="utf-8") as fh:
                json.dump(CACHE, fh, ensure_ascii=False)
        except OSError:
            app.logger.exception("Could not save translation cache")
    return translated


def translate_long_text(text, target, source="en"):
    if target == "en" or not text:
        return text
    chunks = []
    remaining = text
    while remaining:
        if len(remaining) <= 1800:
            chunks.append(remaining)
            break
        cut = remaining.rfind("\n", 0, 1800)
        if cut < 700:
            cut = remaining.rfind(" ", 0, 1800)
        if cut < 700:
            cut = 1800
        chunks.append(remaining[:cut])
        remaining = remaining[cut:].lstrip()
    return "\n".join(to_language(chunk, target, source) for chunk in chunks)


@app.post("/translate-page")
def translate_page():
    body = request.get_json(silent=True)
    texts = body.get("texts") if isinstance(body, dict) else None
    target = normalize_ui_language(body.get("language") if isinstance(body, dict) else "ta")
    if not isinstance(texts, list) or len(texts) > 40 or not all(isinstance(t, str) and len(t) <= 600 for t in texts):
        return jsonify(error="Bad request"), 400
    with ThreadPoolExecutor(max_workers=3) as pool:
        out = list(pool.map(lambda value: to_language(value, target), texts))
    return jsonify(texts=out, language=target)


@app.errorhandler(requests.RequestException)
def failed(e):
    return jsonify(error="Sarvam request failed. Check your API key and internet."), 502


def page(template, **data):
    return render_template(template, schemes=SCHEMES, categories=pages.CATEGORIES,
                           department=pages.DEPARTMENT, category=pages.category, **data)


def find(sid):
    return next((x for x in SCHEMES if x["id"] == sid), None)


@app.get("/")
def home():
    return page("home.html")


@app.get("/schemes")
def directory():
    return page("schemes.html")


@app.get("/scheme/<sid>")
def detail(sid):
    s = find(sid)
    if not s:
        abort(404)
    return page("scheme.html", s=s, saved=is_saved(sid))


@app.get("/eligibility")
def eligibility():
    return page("check.html")


@app.get("/<any(about, transparency):name>")
def info(name):
    return page("info.html", name=name)


@app.post("/check")
def check():
    p = talk.clean(request.get_json(silent=True))
    if "age" not in p:
        return jsonify(error="Enter your age (0 to 120)."), 400
    return jsonify(results=[{
        "id": s["id"], "name": s["name"], "about": s["about"], "why": s["why"], "docs": s["docs"],
        "link": s["link"], "department": pages.DEPARTMENT[s["id"]],
        "category": pages.category(s["id"]), "status": pages.status(s, p)} for s in SCHEMES])


@app.get("/tamil/<sid>")
@app.get("/scheme-translation/<sid>")
def tamil(sid):
    scheme = find(sid)
    if not scheme:
        return jsonify(error="Not found"), 404
    language = normalize_ui_language(request.args.get("language", "ta"))
    translated = to_language(scheme["about"], language)
    audio = None
    if request.args.get("speak"):
        try:
            audio = speak(translated, language)
        except requests.RequestException:
            audio = None
    return jsonify(text=translated, audio=audio, language=language)


def speak(text, language="ta"):
    language_code = SUPPORTED_UI_LANGUAGES[normalize_ui_language(language)]
    return sarvam("/text-to-speech", json={
        "text": text, "language_code": language_code,
        "model": "bulbul:v4-flash"})["audios"][0]


def extract(said, asked, language="ta"):
    question = talk.QUESTIONS.get(asked, "none")
    if language in {"hi", "en"} and question != "none":
        question = to_language(question, language, "ta")
    prompt = talk.PROMPT + "\nThe speaker may answer in Tamil, Hindi, English or a mixture."
    return talk.parse(chat(prompt, f"Question just asked: {question}\nSpeaker said: {said}", 200))


def saved_profile(raw):
    try:
        return talk.clean(json.loads(raw or "{}"))
    except ValueError:
        return {}


def respond(said, asked, profile, language="ta"):
    if said:
        profile.update(extract(said, asked, language))
    asked = talk.next_question(profile)
    ids, reply = (None, talk.QUESTIONS[asked]) if asked else talk.answer(profile)
    if language in {"hi", "en"}:
        reply = to_language(reply, language, "ta")
    try:
        audio = speak(reply, language)
    except requests.RequestException:
        audio = None
    return jsonify(heard=said, profile=profile, asked=asked, reply=reply, ids=ids, audio=audio)


@app.post("/talk")
def converse():
    f = request.files.get("audio")
    typed = request.form.get("text", "").strip()[:500]
    if not f and not typed:
        return jsonify(error="Record or type your answer."), 400
    language = request.form.get("language", "ta")
    language = language if language in {"en", "ta", "hi"} else "ta"
    if f:
        name = "q.mp4" if "mp4" in f.mimetype else "q.webm"
        typed = sarvam("/speech-to-text", files={"file": (name, f.stream, f.mimetype.split(";")[0])},
                       data={"model": "saaras:v4", "mode": "transcribe",
                             "language_code": SUPPORTED_UI_LANGUAGES[language]})["transcript"].strip()
    return respond(typed, request.form.get("asked"), saved_profile(request.form.get("profile")), language)


@app.get("/ask-ai")
def ask_page():
    return page("ask.html")


@app.get("/documents")
def documents_page():
    return page("documents.html")


@app.post("/document-analyze")
def document_analyze():
    """Sarvam Document AI Parse, then Sarvam 105B explains the text."""
    f = request.files.get("document")
    if not f or not f.filename:
        return jsonify(error="Choose a PDF, image or DOCX file."), 400
    mimes = {
        ".pdf": "application/pdf", ".png": "image/png",
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".tif": "image/tiff", ".tiff": "image/tiff",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}
    ext = os.path.splitext(f.filename.lower())[1]
    if ext not in mimes:
        return jsonify(error="Supported formats: PDF, PNG, JPG, TIFF and DOCX."), 400
    raw = f.read()
    if not raw:
        return jsonify(error="The uploaded file is empty."), 400

    lang = request.form.get("language", "en-IN")
    if lang not in {"en-IN", "ta-IN", "hi-IN", "te-IN", "ml-IN", "kn-IN",
                    "bn-IN", "mr-IN", "gu-IN", "pa-IN", "od-IN"}:
        lang = "en-IN"

    try:
        client = sarvam_client()
        job = client.doc_ai.parse(
            file=[(os.path.basename(f.filename), io.BytesIO(raw), mimes[ext])],
            language=lang, output_format="md", content_type="printed")

        status = None
        for _ in range(36):  # maximum 3 minutes
            status = client.doc_ai.get_status(job_id=job.job_id)
            if status.status in {"completed", "partially_completed", "failed", "rejected"}:
                break
            time.sleep(5)

        if status is None or status.status not in {"completed", "partially_completed"}:
            return jsonify(error="Document AI job did not complete. Please try again."), 502

        download = client.doc_ai.get_download_url(job_id=job.job_id)
        with urllib.request.urlopen(download.url, timeout=30) as response:
            archive_bytes = response.read()
        with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
            md_files = [n for n in archive.namelist() if n.lower().endswith(".md")]
            if not md_files:
                return jsonify(error="Document AI returned no text."), 502
            extracted = "\n\n".join(archive.read(n).decode("utf-8", errors="replace") for n in md_files)

        explanation = chat(
            "You are ClaimRight's government-scheme document explainer. Only use facts in the supplied document. "
            "Do not infer eligibility, benefits, deadlines, fees or links. If absent, say 'Not stated in the document'. "
            "Say this is an explanation, not an official eligibility decision. Use these headings: "
            "Scheme name; Purpose and benefits; Eligibility conditions; Required documents; Application steps; "
            "Dates and deadlines; Contact or official links; Details not stated.",
            extracted[:30000], 1200)
        if not explanation:
            return jsonify(error="No explanation came back. Please try again."), 502
        output_language = request.form.get("output_language", "en")
        if output_language not in {"en", "ta", "hi"}:
            output_language = "en"
        explanation = translate_long_text(explanation, output_language)
        return jsonify(job_id=job.job_id, status=status.status,
                       extracted_text=extracted[:40000], analysis=explanation,
                       output_language=output_language)
    except Exception:
        app.logger.exception("Sarvam Document AI failed")
        return jsonify(error="Document analysis failed. Check your API key, credits and server logs."), 502


@app.post("/ask")
def ask_claimright():
    body = request.get_json(silent=True) or {}
    question = str(body.get("question", "")).strip()[:1500]
    if not question:
        return jsonify(error="Type a question first."), 400
    records = "\n".join(f"{x['name']}: {x['about']} Link: {x['link']}" for x in SCHEMES)
    language = body.get("language", "en")
    language_name = {"en": "English", "ta": "Tamil", "hi": "Hindi"}.get(language, "English")
    answer = chat(
        f"You are Ask ClaimRight AI. Reply briefly in {language_name}. Use only these schemes. "
        "Never invent rules, amounts, dates or links. To check eligibility, send users to the "
        "Eligibility page of this site. Schemes:\n" + records, question, 900)
    if not answer:
        return jsonify(error="No answer came back. Please try again."), 502
    return jsonify(answer=answer)


@app.post("/dictate")
def dictate():
    f = request.files.get("audio")
    if not f:
        return jsonify(error="No audio received."), 400
    language = request.form.get("language", "ta")
    language_code = SUPPORTED_UI_LANGUAGES.get(language, "ta-IN")
    out = sarvam("/speech-to-text",
                 files={"file": ("q.wav", f.stream, "audio/wav")},
                 data={"model": "saaras:v4", "mode": "transcribe",
                       "language_code": language_code})
    return jsonify(text=out.get("transcript", ""))


if __name__ == "__main__":
    init_db()
    app.run()
