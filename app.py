import json
import os
from concurrent.futures import ThreadPoolExecutor
import io
import time
import zipfile

import requests
from dotenv import load_dotenv
from flask import Flask, abort, jsonify, render_template, request
from sarvamai import SarvamAI

import pages
import talk
from schemes import SCHEMES

load_dotenv(override=True)
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
API = "https://api.sarvam.ai"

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
        "text": text, "target_language_code": "ta-IN", "model": "bulbul:v4-flash"})["audios"][0]


def extract(said, asked):
    question = talk.QUESTIONS.get(asked, "none")
    out = sarvam("/v2/chat/completions", json={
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
                       data={"model": "saaras:v4", "mode": "transcribe",
                             "language_code": "ta-IN"})["transcript"].strip()
    return respond(typed, request.form.get("asked"), saved_profile(request.form.get("profile")))


@app.get("/ask-ai")
def ask_page():
    return page("ask.html")


@app.get("/documents")
def documents_page():
    return page("documents.html")


@app.post("/document-analyze")
def document_analyze():
    """Real Sarvam Document AI Parse API + Sarvam 105B scheme-guideline analysis."""
    f = request.files.get("document")
    if not f or not f.filename:
        return jsonify(error="Choose a PDF, image or DOCX file."), 400
    allowed = {".pdf", ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".docx"}
    ext = os.path.splitext(f.filename.lower())[1]
    if ext not in allowed:
        return jsonify(error="Supported formats: PDF, PNG, JPG, TIFF and DOCX."), 400
    raw = f.read()
    if not raw:
        return jsonify(error="The uploaded file is empty."), 400
    if len(raw) > 8 * 1024 * 1024:
        return jsonify(error="For this demo, keep the file under 8 MB."), 413

    lang = request.form.get("language", "en-IN")
    if lang not in {"en-IN", "ta-IN", "hi-IN", "te-IN", "ml-IN", "kn-IN",
                    "bn-IN", "mr-IN", "gu-IN", "pa-IN", "od-IN"}:
        lang = "en-IN"

    try:
        client = sarvam_client()
        mime = {
            ".pdf": "application/pdf", ".png": "image/png",
            ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".tif": "image/tiff", ".tiff": "image/tiff",
            ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        }[ext]
        job = client.doc_ai.parse(
            file=[(os.path.basename(f.filename), io.BytesIO(raw), mime)],
            language=lang,
            output_format="md",
            content_type="printed"
        )

        terminal = {"completed", "partially_completed", "failed", "rejected"}
        status = None
        for _ in range(36):  # maximum 3 minutes
            status = client.doc_ai.get_status(job_id=job.job_id)
            if status.status in terminal:
                break
            time.sleep(5)

        if status is None or status.status not in {"completed", "partially_completed"}:
            return jsonify(error=f"Document AI job did not complete (status: {getattr(status, 'status', 'timeout')}).",
                           job_id=job.job_id), 502

        download = client.doc_ai.get_download_url(job_id=job.job_id)
        import urllib.request
        with urllib.request.urlopen(download.url, timeout=30) as response:
            archive_bytes = response.read()
        with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
            md_files = [n for n in archive.namelist() if n.lower().endswith(".md")]
            if not md_files:
                return jsonify(error="Document AI completed but returned no Markdown file.",
                               job_id=job.job_id), 502
            extracted = "\n\n".join(archive.read(n).decode("utf-8", errors="replace") for n in md_files)

        # Ground the explanation in the actual OCR output; do not invent missing conditions.
        summary = client.chat.completions_v2(
            model="sarvam-105b",
            temperature=0,
            max_tokens=1200,
            messages=[
                {"role": "system", "content":
                 "You are ClaimRight's government-scheme document explainer. Only use facts present in the supplied document. "
                 "Do not infer eligibility, benefits, deadlines, fees or official links. If absent, say 'Not stated in the document'. "
                 "Clearly tell users this is an explanation, not an official eligibility decision. Use these headings: "
                 "Scheme name; Purpose and benefits; Eligibility conditions; Required documents; Application steps; "
                 "Dates and deadlines; Contact or official links; Details not stated."},
                {"role": "user", "content": extracted[:30000]}
            ]
        )
        explanation = summary.choices[0].message.content
        return jsonify(job_id=job.job_id, status=status.status,
                       extracted_text=extracted[:40000], analysis=explanation)
    except Exception as exc:
        app.logger.exception("Sarvam Document AI failed")
        return jsonify(error="Document analysis failed. Check your API key, Sarvam access/credits and server logs.",
                       detail=str(exc)[:500]), 502
@app.post("/ask")
def ask_claimright():
    body = request.get_json(silent=True) or {}
    question = str(body.get("question", "")).strip()[:1500]
    if not question:
        return jsonify(error="Type a question first."), 400

    records = "\n".join(f"{x['name']}: {x['about']} Link: {x['link']}" for x in SCHEMES)
    try:
        result = sarvam("/v1/chat/completions", json={
            "model": "sarvam-105b", "temperature": 0.1, "max_tokens": 900, "reasoning_effort": None,
            "messages": [
                {"role": "system", "content":
                 "You are Ask ClaimRight AI. Reply briefly in the user's language. Use only these schemes. "
                 "Never invent rules, amounts, dates or links. To check eligibility, send users to the "
                 "Eligibility page of this site. Schemes:\n" + records},
                {"role": "user", "content": question}]})
        answer = result["choices"][0]["message"].get("content")
        if not answer:
            print("Empty answer:", result)
            return jsonify(error="No answer came back. Please try again."), 502
        return jsonify(answer=answer)
    except (requests.RequestException, KeyError, IndexError):
        app.logger.exception("Ask ClaimRight AI failed")
        return jsonify(error="Ask ClaimRight AI is temporarily unavailable. Check your API key and credits."), 502


if __name__ == '__main__':
    app.run()
