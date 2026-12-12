from flask_cors import CORS
from settings import settings_bp
from history import history_bp
from flask import Flask, jsonify, session
from auth import auth_bp
from reports import reports_bp

app = Flask(__name__)

app.secret_key = "cekdulu_secret_key_2026"

CORS(app, supports_credentials=True, origins=["http://127.0.0.1:5500"])

app.register_blueprint(reports_bp)
app.register_blueprint(history_bp)
app.register_blueprint(settings_bp)
app.register_blueprint(auth_bp)

@app.route("/")
def home():
    return "AOL-AI Backend is Running!"

@app.route("/api/test")
def test():
    return jsonify({
        "status": "success",
        "message": "Backend AOL-AI berhasil terhubung!"
    })

@app.route("/api/me")
def current_user():
    if "user_id" not in session:
        return jsonify({
            "status": "error",
            "message": "Belum login."
        }), 401

    return jsonify({
        "status": "success",
        "user_id": session["user_id"],
        "name": session["user_name"],
        "email": session["user_email"]
    }), 200

@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()

    return jsonify({
        "status": "success",
        "message": "Logout berhasil."
    }), 200

if __name__ == "__main__":
    app.run(debug=True)
