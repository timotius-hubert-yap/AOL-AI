"""Pemeriksaan nomor telepon: normalisasi, sinyal lemah, dan basis data laporan (SQLite).
CATATAN: angka nomor sendiri hampir tidak punya sinyal. Bukti terkuat = jumlah laporan dari pengguna."""
import os, re, csv, sqlite3, time

DB = os.getenv("CEKDULU_DB", "data/reports.db")
PHONE_RE = re.compile(r"(?<![\d.,])(?:\+?62|0)[\s\-]?8\d{1,3}[\s\-]?\d{3,4}[\s\-]?\d{2,5}(?![\d])|(?<![\d])\+(?!62)\d{1,3}[\s\-]?\d[\d\s\-]{6,12}\d")

def find_phones(text): return [m.group(0).strip() for m in PHONE_RE.finditer(text)]

def normalize(raw):
    s = re.sub(r"[^\d+]", "", raw)
    if s.startswith("+62"): nat = s[3:].lstrip("0"); cc = "62"
    elif s.startswith("62") and len(s) >= 10: nat = s[2:].lstrip("0"); cc = "62"
    elif s.startswith("0"): nat = s[1:]; cc = "62"
    elif s.startswith("+"): return {"e164": s, "country": "asing", "type": "asing", "valid": 8 <= len(s) - 1 <= 15}
    else: nat = s; cc = "62"
    kind = "mobile" if nat.startswith("8") else "landline"
    valid = (9 <= len(nat) <= 12) if kind == "mobile" else (6 <= len(nat) <= 11)
    return {"e164": "+62" + nat, "country": "ID", "type": kind, "valid": valid}

def _con():
    os.makedirs(os.path.dirname(DB) or ".", exist_ok=True)
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY, number TEXT, category TEXT, note TEXT, created REAL)")
    c.execute("CREATE INDEX IF NOT EXISTS ix_num ON reports(number)")
    if c.execute("SELECT COUNT(*) FROM reports").fetchone()[0] == 0 and os.path.exists("data/reported_demo.csv"):
        for r in csv.DictReader(open("data/reported_demo.csv", encoding="utf-8")):   # DATA DEMO (nomor fiktif)
            c.execute("INSERT INTO reports(number,category,note,created) VALUES(?,?,?,?)", (normalize(r["number"])["e164"], r["category"], "DEMO", time.time()))
        c.commit()
    return c

def report_number(raw, category="lainnya", note=""):
    n = normalize(raw)
    if not n["valid"]: return {"ok": False, "error": "Format nomor tidak valid."}
    c = _con(); c.execute("INSERT INTO reports(number,category,note,created) VALUES(?,?,?,?)", (n["e164"], category[:40], note[:300], time.time()))
    c.commit(); c.close(); return {"ok": True, "number": n["e164"]}

def reports_for(e164):
    c = _con(); rows = c.execute("SELECT category, COUNT(*) FROM reports WHERE number=? GROUP BY category", (e164,)).fetchall(); c.close()
    return {"count": sum(n for _, n in rows), "categories": {k: n for k, n in rows}}

def report_score(n): return 0.0 if n == 0 else (0.4 if n == 1 else (0.65 if n < 5 else 0.85))

def label_of(s): return "aman" if s < 0.35 else ("waspada" if s < 0.65 else "bahaya")

def check_number(raw, context_text=""):
    n = normalize(raw); reasons = []; score = 0.0
    if not n["valid"]:
        return {"input": raw, **n, "reports": {"count": 0, "categories": {}}, "score": 0.0, "label": "waspada",
                "reasons": ["Format nomor tidak lazim, periksa kembali penulisannya."], "known": False}
    rep = reports_for(n["e164"])
    if rep["count"]:
        cats = ", ".join(rep["categories"]); score = report_score(rep["count"])
        reasons.append(f"Nomor ini sudah dilaporkan {rep['count']} kali ({cats}).")
    if n["type"] == "asing":
        score = max(score, 0.3); reasons.append("Kode negara asing. Waspada jika mengaku dari bank, kurir, atau keluarga.")
    ctx = context_text.lower()
    if n["type"] == "mobile" and re.search(r"\b(bank|ojk|kurir|polisi|bca|bri|bni|mandiri|kominfo|customer service)\b", ctx):
        score = max(score, 0.35); reasons.append("Mengaku instansi resmi tetapi memakai nomor seluler pribadi. Layanan resmi biasanya memakai nomor layanan khusus.")
    if not reasons: reasons.append("Belum ada laporan untuk nomor ini. Ini bukan jaminan aman.")
    return {"input": raw, **n, "reports": rep, "score": round(score, 3), "label": label_of(score), "reasons": reasons, "known": rep["count"] > 0}
