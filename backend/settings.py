
from flask import Blueprint, request, jsonify, session
from database import get_db_connection

settings_bp = Blueprint("settings", __name__)

@settings_bp.route("/api/settings", methods=["GET"])
def get_settings():
    if "user_id" not in session:
        return jsonify({"status": "error", "message": "Belum login."}), 401

    user_id = session["user_id"]
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM user_settings WHERE user_id = %s",
        (user_id,)
    )
    settings = cursor.fetchone()

    if not settings:
        cursor.execute(
            "INSERT INTO user_settings (user_id) VALUES (%s)",
            (user_id,)
        )
        db.commit()

        cursor.execute(
            "SELECT * FROM user_settings WHERE user_id = %s",
            (user_id,)
        )
        settings = cursor.fetchone()

    cursor.close()
    db.close()

    return jsonify({"status": "success", "settings": settings}), 200


@settings_bp.route("/api/settings", methods=["POST"])
def update_settings():
    if "user_id" not in session:
        return jsonify({"status": "error", "message": "Belum login."}), 401

    data = request.get_json()
    user_id = session["user_id"]

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute("""
        INSERT INTO user_settings
        (user_id, notif_otomatis, simpan_screenshot, mode_keluarga, bantu_ai)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
        notif_otomatis = VALUES(notif_otomatis),
        simpan_screenshot = VALUES(simpan_screenshot),
        mode_keluarga = VALUES(mode_keluarga),
        bantu_ai = VALUES(bantu_ai)
    """, (
        user_id,
        data.get("notif_otomatis", 1),
        data.get("simpan_screenshot", 0),
        data.get("mode_keluarga", 1),
        data.get("bantu_ai", 0)
    ))

    db.commit()
    cursor.close()
    db.close()

    return jsonify({"status": "success", "message": "Pengaturan berhasil disimpan."}), 200


@settings_bp.route("/api/delete-my-data", methods=["DELETE"])
def delete_my_data():
    if "user_id" not in session:
        return jsonify({
            "status": "error",
            "message": "Belum login."
        }), 401

    user_id = session["user_id"]

    db = get_db_connection()
    cursor = db.cursor()

    try:
        # Hapus riwayat pengecekan milik pengguna
        cursor.execute(
            "DELETE FROM check_history WHERE user_id = %s",
            (user_id,)
        )

        # Hapus laporan milik pengguna
        cursor.execute(
            "DELETE FROM reports WHERE user_id = %s",
            (user_id,)
        )

        # Hapus pengaturan milik pengguna
        cursor.execute(
            "DELETE FROM user_settings WHERE user_id = %s",
            (user_id,)
        )

        db.commit()

        return jsonify({
            "status": "success",
            "message": "Semua data berhasil dihapus."
        }), 200

    except Exception as e:
        db.rollback()
        return jsonify({
            "status": "error",
            "message": "Gagal menghapus data."
        }), 500

    finally:
        cursor.close()
        db.close()
