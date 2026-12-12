
from flask import Blueprint, request, jsonify, session
from database import get_db_connection

history_bp = Blueprint("history", __name__)


@history_bp.route("/api/history", methods=["POST"])
def save_history():
    if "user_id" not in session:
        return jsonify({
            "status": "error",
            "message": "Silakan login terlebih dahulu."
        }), 401

    data = request.get_json(silent=True) or {}

    target = data.get("target", "").strip()
    result = data.get("result", "").strip()
    description = data.get("description", "").strip()

    if not target or not result:
        return jsonify({
            "status": "error",
            "message": "Data pengecekan belum lengkap."
        }), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO check_history
            (user_id, target, result, description)
            VALUES (%s, %s, %s, %s)
        """, (
            session["user_id"],
            target,
            result,
            description
        ))

        conn.commit()

        return jsonify({
            "status": "success",
            "message": "Riwayat berhasil disimpan!"
        }), 201

    finally:
        cursor.close()
        conn.close()


@history_bp.route("/api/history", methods=["GET"])
def get_history():
    if "user_id" not in session:
        return jsonify({
            "status": "error",
            "message": "Silakan login terlebih dahulu."
        }), 401

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT id, target, result, description, checked_at
            FROM check_history
            WHERE user_id = %s
            ORDER BY checked_at DESC
            LIMIT 5
        """, (session["user_id"],))

        histories = cursor.fetchall()

        for item in histories:
            item["checked_at"] = item["checked_at"].strftime(
                "%Y-%m-%d %H:%M:%S"
            )

        return jsonify({
            "status": "success",
            "history": histories
        }), 200

    finally:
        cursor.close()
        conn.close()
