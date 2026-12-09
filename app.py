from flask import Flask, request, jsonify, send_from_directory
import phone, url_model
from flask_cors import CORS
from chatbot import Chatbot

app = Flask(__name__, static_folder="static")
app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024   # batas upload 6 MB
CORS(app)                       # izinkan frontend di origin lain memanggil API
bot = Chatbot()

@app.post("/api/chat")
def chat():
    d = request.get_json(silent=True) or {}
    return jsonify(bot.respond(d.get("message", ""), d.get("session_id")))

@app.post("/api/analyze")
def analyze():
    d = request.get_json(silent=True) or {}
    return jsonify(bot.analyze(d.get("text", "")))

@app.post("/api/analyze-image")
def analyze_image():
    f = request.files.get("image")
    if not f: return jsonify(error="Kirim file gambar di field 'image' (multipart/form-data)."), 400
    return jsonify(bot.respond_image(f.read(), request.form.get("session_id")))

@app.post("/api/check-url")
def check_url_ep():
    return jsonify(url_model.check_url((request.get_json(silent=True) or {}).get("url", "")))

@app.post("/api/check-number")
def check_number_ep():
    d = request.get_json(silent=True) or {}
    return jsonify(phone.check_number(d.get("number", ""), d.get("context", "")))

@app.post("/api/report-number")
def report_number_ep():
    d = request.get_json(silent=True) or {}
    r = phone.report_number(d.get("number", ""), d.get("category", "lainnya"), d.get("note", ""))
    return jsonify(r), (200 if r["ok"] else 400)

@app.get("/api/health")
def health():
    return jsonify(status="ok")

@app.get("/")
def index():
    return send_from_directory("static", "index.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
