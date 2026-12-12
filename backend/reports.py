

from flask import Blueprint, request, jsonify, session
from database import get_db_connection

reports_bp = Blueprint("reports", __name__)

@reports_bp.route("/api/reports", methods=["POST"])
def create_report():
    data = request.get_json(silent=True) or {}

    report_type = data.get("type")
    target = data.get("target", "").strip()
    modus = data.get("modus")
    story = data.get("story", "").strip()
    anonymous = data.get("anonymous", True)

    if not report_type or not target or not modus:
        return jsonify({
            "status": "error",
            "message": "Jenis laporan, target, dan modus wajib diisi."
        }), 400

    user_id = session.get("user_id")

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO reports
            (user_id, type, target, modus, story, anonymous)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (user_id, report_type, target, modus, story, anonymous))

        conn.commit()
        report_id = cursor.lastrowid

    finally:
        cursor.close()
        conn.close()

    return jsonify({
        "status": "success",
        "message": "Laporan berhasil disimpan!",
        "report_id": report_id
    }), 201
