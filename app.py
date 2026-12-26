import json
import os
from concurrent.futures import ThreadPoolExecutor

import requests
from dotenv import load_dotenv
from flask import Flask, abort, jsonify, render_template, request

import pages
import talk
from schemes import SCHEMES

load_dotenv(override=True)
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
API = "https://api.sarvam.ai"


def sarvam(path, **kwargs):
    r = requests.post(API + path, timeout=45,
                      headers={"api-subscription-key": os.getenv("SARVAM_API_KEY", "")}, **kwargs)
    if not r.ok:
        print(r.status_code, r.text)
    r.raise_for_status()
    return r.json()


def translate(text):
    return sarvam("/translate", json={
        "input": text, "source_language_code": "en-IN",
        "target_language_code": "ta-IN", "model": "sarvam-translate:v1"})["translated_text"]


CACHE_FILE = "translations.json"
try:
    with open(CACHE_FILE, encoding="utf-8") as fh:
        CACHE = json.load(fh)
except (OSError, ValueError):
    CACHE = {}


def to_tamil(text):
    if text not in CACHE:
        try:
            CACHE[text] = translate(text)
        except (requests.RequestException, KeyError):
            return text  # keep English, try again next time
    return CACHE[text]


@app.post("/translate-page")
def translate_page():
    body = request.get_json(silent=True)
    texts = body.get("texts") if isinstance(body, dict) else None
    if not isinstance(texts, list) or len(texts) > 40 or not all(isinstance(t, str) and len(t) <= 600 for t in texts):
        return jsonify(error="Bad request"), 400
    with ThreadPoolExecutor(max_workers=3) as pool:
        out = list(pool.map(to_tamil, texts))
    with open(CACHE_FILE, "w", encoding="utf-8") as fh:
        json.dump(dict(CACHE), fh, ensure_ascii=False)
    return jsonify(texts=out)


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
    return page("scheme.html", s=s)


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
def tamil(sid):
    s = find(sid)
    if not s:
        return jsonify(error="Not found"), 404
    text = translate(s["about"])
    audio = None
    if request.args.get("speak"):
        audio = speak(text)
    return jsonify(text=text, audio=audio)


def speak(text):
    return sarvam("/text-to-speech", json={
        "text": text, "target_language_code": "ta-IN", "model": "bulbul:v3"})["audios"][0]


def extract(said, asked):
    question = talk.QUESTIONS.get(asked, "none")
    out = sarvam("/v1/chat/completions", json={
        "model": "sarvam-105b", "temperature": 0, "reasoning_effort": None, "max_tokens": 200,
        "messages": [{"role": "system", "content": talk.PROMPT},
                     {"role": "user", "content": f"Question just asked: {question}\nSpeaker said: {said}"}]})
    return talk.parse(out["choices"][0]["message"]["content"])


def saved_profile(raw):
    try:
        return talk.clean(json.loads(raw or "{}"))
    except ValueError:
        return {}


def respond(said, asked, profile):
    if said:
        profile.update(extract(said, asked))
    asked = talk.next_question(profile)
    ids, reply = (None, talk.QUESTIONS[asked]) if asked else talk.answer(profile)
    try:
        audio = speak(reply)
    except requests.RequestException:
        audio = None  # the text reply still works
    return jsonify(heard=said, profile=profile, asked=asked, reply=reply, ids=ids, audio=audio)


@app.post("/talk")
def converse():
    f = request.files.get("audio")
    typed = request.form.get("text", "").strip()[:500]
    if not f and not typed:
        return jsonify(error="Record or type your answer."), 400
    if f:
        name = "q.mp4" if "mp4" in f.mimetype else "q.webm"
        typed = sarvam("/speech-to-text", files={"file": (name, f.stream, f.mimetype.split(";")[0])},
                       data={"model": "saaras:v3", "mode": "transcribe",
                             "language_code": "ta-IN"})["transcript"].strip()
    return respond(typed, request.form.get("asked"), saved_profile(request.form.get("profile")))


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")