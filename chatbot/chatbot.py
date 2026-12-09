"""Mesin percakapan CekDulu: model ML + sinyal aturan + alur dialog (Bahasa Indonesia)."""
import re, uuid, joblib
from signals import analyze_text, find_urls
from url_model import check_url
from phone import find_phones, check_number, report_number

HOTLINES = ("Kanal resmi: cekrekening.id (cek rekening penipu), aduannomor.id (lapor nomor), "
            "OJK 157 (layanan konsumen), dan polisi/kanal pengaduan siber. Pastikan nomornya kamu ambil "
            "dari situs atau aplikasi resmi, bukan dari pesan yang kamu terima.")
DISCLAIMER = "Catatan: ini prediksi AI, bukan keputusan hukum. Kalau ragu, verifikasi lewat kanal resmi."

EDU = {
 "otp":("OTP/PIN/password","Kode OTP, PIN, dan password bersifat rahasia. Bank, e-wallet, dan marketplace resmi tidak pernah memintanya lewat chat atau telepon. Siapa pun yang memintanya, apa pun alasannya, adalah penipu."),
 "apk":("File .apk","Jangan pasang file .apk yang dikirim lewat chat (undangan, resi, tagihan, update bank). File itu bisa membaca SMS/OTP dan mengambil alih HP. Pasang aplikasi hanya dari Play Store/App Store."),
 "kurir":("Paket/kurir palsu","Kurir asli tidak meminta kamu mengunduh aplikasi atau mengisi data kartu. Cek resi langsung di situs/aplikasi ekspedisi yang kamu ketik sendiri alamatnya, bukan dari link di pesan."),
 "keluarga":("Mama minta pulsa / ganti nomor","Penipu memanfaatkan rasa sayang dan panik. Sebelum transfer, telepon nomor lama keluarga atau tanyakan hal yang hanya kalian berdua tahu. Jangan transfer hanya karena chat mendesak."),
 "kerja":("Lowongan kerja palsu","Perusahaan resmi tidak meminta biaya administrasi atau deposit. Gaji besar tanpa pengalaman dan tugas 'like/subscribe' berhadiah adalah tanda bahaya."),
 "investasi":("Investasi bodong","Janji untung pasti dan harian tanpa risiko itu tidak masuk akal. Cek legalitas di OJK (157) dan Bappebti sebelum menyetor uang."),
 "pinjol":("Pinjol ilegal","Pinjol resmi terdaftar di OJK. Ancaman menyebar data ke kontak adalah pelanggaran hukum. Jangan bayar ke rekening pribadi, dan simpan bukti ancamannya."),
 "link":("Link phishing","Periksa domain sebelum klik: apakah ejaannya persis situs resmi? Waspada link pendek (bit.ly, s.id), alamat IP, atau domain aneh (.xyz, .top). Lebih aman ketik alamat resmi sendiri."),
 "qr":("QR code palsu","QR di tempat umum bisa ditempel penipu. Cek apakah stiker QR menutupi QR lain dan pastikan nama penerima di aplikasi sesuai sebelum membayar."),
 "hadiah":("Hadiah/undian palsu","Kamu tidak mungkin menang undian yang tidak pernah kamu ikuti. Kalau diminta bayar 'pajak' atau 'ongkos kirim' hadiah, itu penipuan."),
 "bansos":("Bantuan sosial palsu","Penyaluran bansos resmi tidak meminta PIN ATM atau OTP lewat chat. Cek lewat aplikasi/website resmi pemerintah."),
 "psikologi":("Kenapa kita mudah tertipu","Penipu menyerang cara kerja otak: tekanan waktu, takut, otoritas, dan iming-iming untung membuat kita berpikir pendek. Aturan sederhananya: berhenti 10 detik, tarik napas, lalu verifikasi lewat kanal lain sebelum bertindak."),
}
EDU_KEYS = [("otp",r"\b(otp|pin|password|kata sandi)\b"),("apk",r"\bapk\b"),("kurir",r"\b(kurir|paket|resi|ekspedisi)\b"),
 ("keluarga",r"\b(mama|papa|ganti nomor|nomor baru|pulsa)\b"),("kerja",r"\b(lowongan|part ?time|kerja online|loker)\b"),
 ("investasi",r"\b(investasi|kripto|saham|profit|trading)\b"),("pinjol",r"\b(pinjol|pinjaman online|debt ?collector)\b"),
 ("link",r"\b(phishing|link|tautan|url|domain)\b"),("qr",r"\bqr\b"),("hadiah",r"\b(hadiah|undian|giveaway)\b"),
 ("bansos",r"\b(bansos|bantuan sosial|blt|pkh)\b"),("psikologi",r"\b(kenapa|mengapa).*(tertipu|percaya)|psikologi|bias")]
Q_RE = re.compile(r"^\s*(apa itu|apa yang|apa|gimana|bagaimana|kenapa|mengapa|cara|jelaskan|ciri|tips|bedanya|apakah)\b", re.I)
VICTIM_RE = re.compile(r"(sudah|udah|telanjur|terlanjur|kelepasan).{0,25}(transfer|tf|kasih|kirim|beri|klik|install|instal|pasang|buka|isi)|kena tipu|ketipu|tertipu|dibobol|saldo.{0,15}(hilang|berkurang)|uang.{0,15}hilang|akun.{0,15}(diretas|dibajak)", re.I)
GREET_RE = re.compile(r"^\s*(hai|halo|hello|hi|pagi|siang|sore|malam|assalamualaikum|permisi|p)\b[!. ]*$", re.I)
THANKS_RE = re.compile(r"\b(terima kasih|makasih|thanks|thx|tengkyu)\b", re.I)
HELP_RE = re.compile(r"\b(bantuan|bisa apa|fitur|help|menu|cara pakai)\b", re.I)
PHONE_ONLY = re.compile(r"^\s*(?:cek|nomor|no\.?)?\s*[:\-]?\s*(\+?62|0)[\d\s\-]{8,15}\s*$", re.I)

def label_of(score):
    return "aman" if score < 0.35 else ("waspada" if score < 0.65 else "bahaya")

class Chatbot:
    def __init__(self, model_path="model/scam_model.joblib"):
        self.model = joblib.load(model_path)
        self.sessions = {}

    # ---------- analisis ----------
    def analyze(self, text):
        ml = float(self.model.predict_proba([text])[0][1])
        rule, sig = analyze_text(text)
        score = 0.65 * ml + 0.35 * rule
        ids = {s["id"] for s in sig}
        if ids & {"otp", "apk"}:
            score = max(score, 0.8)       # permintaan data rahasia / file apk = bahaya
        if ids & {"uang"} and ids & {"nomor_baru", "rahasia", "urgensi"}:
            score = max(score, 0.75)
        # link: model URL (Random Forest) + aturan; nomor: basis data laporan
        links = [check_url(u) for u in dict.fromkeys(find_urls(text))]
        phones = [check_number(p, text) for p in dict.fromkeys(find_phones(text))]
        for l in links:
            if l["ml_probability"] >= 0.5 and l["label"] != "aman":
                sig.append({"id": "url_ml", "tactic": "Link mencurigakan (model)",
                            "explanation": f"Model URL menilai {l['url'][:40]} berisiko ({round(l['ml_probability']*100)}%)."})
        for p in phones:
            if p["score"] >= 0.35:
                sig.append({"id": "phone", "tactic": "Nomor mencurigakan", "explanation": " ".join(p["reasons"])})
        if links:  score = max(score, 0.9 * max(l["score"] for l in links) if any(l["label"] == "bahaya" for l in links) else score)
        if phones: score = max(score, max(p["score"] for p in phones))
        score = min(score, 1.0)
        return {"label": label_of(score), "score": round(score * 100), "ml_probability": round(ml, 3),
                "rule_score": round(rule, 3), "signals": sig, "links": links, "phones": phones}

    def _analysis_reply(self, text, s):
        a = self.analyze(text)
        head = {"bahaya": "Hasil: BAHAYA. Pesan ini sangat mungkin penipuan.",
                "waspada": "Hasil: WASPADA. Ada tanda-tanda mencurigakan, jangan buru-buru percaya.",
                "aman": "Hasil: tidak ditemukan indikasi kuat penipuan."}[a["label"]]
        lines = [f"{head} (skor risiko {a['score']}/100)"]
        if a["signals"] and a["label"] != "aman":
            lines.append("\nYang bikin aku curiga:")
            for g in a["signals"][:4]:
                lines.append(f"- {g['tactic']}: {g['explanation']}")
        for l in a["links"][:2]:
            lines.append(f"\nLink {l['url'][:45]}: {l['label'].upper()} (skor {round(l['score']*100)}/100)")
        for p in a["phones"][:2]:
            lines.append(f"\nNomor {p['input']}: {p['label'].upper()}. {p['reasons'][0]}")
        advice = {"bahaya": "Jangan klik link, jangan kirim OTP/PIN/uang, dan jangan balas. Blokir pengirim lalu laporkan.",
                  "waspada": "Verifikasi dulu lewat kanal resmi (aplikasi atau nomor yang tertera di kartu/situs resmi). Jangan beri data pribadi.",
                  "aman": "Tetap hati-hati: jangan pernah membagikan OTP/PIN kepada siapa pun."}[a["label"]]
        lines += ["\n" + advice, "\n" + DISCLAIMER]
        qr = ["Jelaskan lebih detail", "Cek pesan lain"]
        ids = {g["id"] for g in a["signals"]}
        if a["label"] != "aman" and ids & {"otp", "apk", "uang", "url", "nomor_baru"}:
            lines.append("\nApakah kamu sudah sempat klik link, memberi kode, atau mengirim uang?")
            qr = ["Sudah", "Belum", "Tidak yakin"]; s["pending"] = "victim_check"
        return "\n".join(lines), qr, a

    # ---------- dialog ----------
    def respond(self, message, session_id=None):
        sid = session_id or str(uuid.uuid4())
        s = self.sessions.setdefault(sid, {"pending": None})
        msg = (message or "").strip()
        reply, qr, analysis = self._route(msg, s)
        return {"session_id": sid, "reply": reply, "quick_replies": qr, "analysis": analysis}

    def _route(self, msg, s):
        low = msg.lower()
        if not msg:
            return "Tempel pesan, link, atau ceritakan kejadiannya, nanti aku bantu cek.", ["Cara kerja", "Contoh modus"], None
        if s.get("pending") == "victim_check":
            if re.fullmatch(r"\s*(sudah|udah|iya|ya|sempat)\W*", low):
                s["pending"] = None; return self._victim(), ["Cara lapor", "Tanya hal lain"], None
            if re.fullmatch(r"\s*(belum|belom|tidak|nggak|enggak|ga|gak|engga)\W*", low):
                s["pending"] = None
                return ("Bagus, kamu berhenti di waktu yang tepat. Blokir pengirimnya, jangan balas, dan hapus pesannya setelah dilaporkan. "
                        "Mau aku jelaskan cara melaporkannya?"), ["Cara lapor", "Cek pesan lain"], None
            if re.search(r"tidak yakin|ragu|entah", low):
                s["pending"] = None
                return ("Tidak apa-apa. Cek dengan jujur: apakah kamu mengetik kode/PIN, menekan link lalu mengisi data, atau memasang file? "
                        "Kalau salah satunya iya, anggap sudah terjadi dan lakukan langkah darurat berikut.\n\n" + self._victim()), ["Cara lapor"], None
            s["pending"] = None
        if VICTIM_RE.search(msg):
            return self._victim(), ["Cara lapor", "Cek pesan lain"], None
        if GREET_RE.match(msg):
            return ("Halo! Aku asisten CekDulu. Kirim pesan, link, atau ceritakan kejadiannya, nanti aku bantu nilai apakah itu penipuan.",
                    ["Cek pesan mencurigakan", "Contoh modus", "Aku sudah kena tipu"], None)
        if THANKS_RE.search(low):
            return "Sama-sama! Kalau ada pesan mencurigakan lagi, kirim ke sini sebelum kamu klik atau membalas.", ["Cek pesan lain"], None
        if re.search(r"cara lapor|lapor(kan)?\b", low) and len(msg) < 40:
            return ("Cara melapor:\n1. Simpan bukti (screenshot chat, nomor, link, bukti transfer).\n"
                    "2. Kalau ada kerugian uang, segera hubungi bank/e-wallet lewat call center resmi.\n"
                    "3. Laporkan ke kanal resmi.\n" + HOTLINES), ["Aku sudah kena tipu", "Cek pesan lain"], None
        if re.search(r"contoh modus|jenis penipuan|modus apa", low):
            return ("Modus yang paling sering: OTP/PIN diminta, kurir/paket palsu, file .apk, mama minta pulsa, lowongan kerja palsu, "
                    "investasi bodong, pinjol ilegal, dan hadiah undian. Mau dijelaskan yang mana?"), ["OTP", ".apk", "Paket palsu", "Mama minta pulsa"], None
        if re.fullmatch(r"\s*(cek pesan mencurigakan|cek pesan lain|cek pesan)\s*", low):
            return "Silakan tempel isi pesannya (atau link-nya) di sini.", [], None
        if re.fullmatch(r"\s*(cara kerja|jelaskan lebih detail)\s*", low):
            return ("Aku memakai model machine learning (TF-IDF + Logistic Regression) yang dilatih untuk membedakan pesan penipuan dan pesan biasa, "
                    "ditambah aturan yang mendeteksi taktik manipulasi (urgensi, rasa takut, otoritas palsu, iming-iming hadiah) dan link berbahaya. "
                    "Hasilnya skor risiko 0-100. Aku bisa salah, jadi anggap ini peringatan dini, bukan vonis."), ["Cek pesan mencurigakan"], None
        if HELP_RE.search(low) and len(msg) < 40:
            return ("Aku bisa: (1) menilai pesan/link yang kamu tempel, (2) menjelaskan modus penipuan, (3) memandu langkah darurat kalau kamu "
                    "sudah terlanjur, (4) menjelaskan cara melapor."), ["Cek pesan mencurigakan", "Contoh modus", "Aku sudah kena tipu"], None
        m = re.match(r"\s*(?:tolong\s+)?lapor(?:kan)?\s+(?:nomor\s+)?(\+?[\d][\d\s\-]{8,16})\s*(.*)$", msg, re.I)
        if m:
            cat = next((EDU[k][0].lower() for k, pat in EDU_KEYS if re.search(pat, m.group(2).lower())), "lainnya")
            r = report_number(m.group(1), cat, m.group(2))
            return (("Terima kasih, laporanmu untuk nomor itu sudah dicatat (kategori: %s). Laporan membantu pengguna lain mengenali nomor penipu." % cat)
                    if r["ok"] else "Format nomornya belum valid, coba tulis ulang."), ["Cek pesan lain"], None
        if PHONE_ONLY.match(msg):
            c = check_number(msg); a = {"label": c["label"], "score": round(c["score"] * 100), "signals": [], "links": [], "phones": [c]}
            extra = (("\nBelum ada laporan bukan berarti aman. " if not c["known"] else "\n") +
                     "Kalau nomor ini mengirim pesan, tempel isinya ke sini supaya bisa kuanalisis. Untuk verifikasi lanjut: aduannomor.id.")
            return f"Nomor {c['e164']}: {c['label'].upper()}. " + " ".join(c["reasons"]) + extra, ["Cek pesan mencurigakan", "Cara lapor"], a
        is_question = bool(Q_RE.search(msg)) and not find_urls(msg) and len(msg) < 90
        if is_question or len(msg) < 25 and not find_urls(msg):
            for key, pat in EDU_KEYS:
                if re.search(pat, low):
                    title, body = EDU[key]
                    return f"{title}\n{body}\n\nPunya pesan terkait? Tempel di sini, aku cek.", ["Cek pesan mencurigakan", "Contoh modus"], None
        if len(msg) >= 25 or find_urls(msg):
            return self._analysis_reply(msg, s)
        return ("Aku belum paham maksudnya. Coba tempel isi pesan/link yang mencurigakan, atau ceritakan kejadiannya dengan lebih lengkap."), \
               ["Cek pesan mencurigakan", "Contoh modus"], None

    def respond_image(self, data, session_id=None):
        from ocr import read_image            # impor di sini agar server tetap jalan tanpa Tesseract
        sid = session_id or str(uuid.uuid4()); st = self.sessions.setdefault(sid, {"pending": None})
        try:
            r = read_image(data)
        except Exception as e:
            return {"session_id": sid, "reply": "Gambarnya tidak bisa dibaca (%s). Coba kirim screenshot yang lebih jelas." % str(e)[:80],
                    "quick_replies": ["Cek pesan mencurigakan"], "analysis": None, "extracted_text": "", "qr": []}
        text = (r["text"] + " " + " ".join(r["qr"])).strip()
        if len(text) < 8:
            return {"session_id": sid, "reply": "Aku tidak menemukan teks atau QR yang terbaca. Coba screenshot yang lebih jelas atau ketik isinya.",
                    "quick_replies": ["Cek pesan mencurigakan"], "analysis": None, "extracted_text": r["text"], "qr": r["qr"]}
        reply, qr, a = self._analysis_reply(text, st)
        pre = "Teks yang terbaca: \"%s\"" % (r["text"][:160].replace("\n", " ") + ("…" if len(r["text"]) > 160 else ""))
        if r["qr"]: pre += "\nQR berisi: " + ", ".join(r["qr"])[:160]
        if r["ocr_confidence"] < 60: pre += "\n(Keyakinan OCR rendah, hasil bisa kurang akurat. Coba gambar lebih jelas.)"
        note = "\n\nAku hanya membaca isi gambar. Aku tidak bisa memastikan screenshot itu asli atau sudah diedit."
        return {"session_id": sid, "reply": pre + "\n\n" + reply + note, "quick_replies": qr, "analysis": a,
                "extracted_text": r["text"], "qr": r["qr"], "ocr_confidence": r["ocr_confidence"]}

    def _victim(self):
        return ("Tenang dulu, tindakan cepat sangat membantu. Lakukan berurutan:\n"
                "1. Hubungi bank/e-wallet lewat call center resmi (dari kartu atau aplikasi), minta blokir sementara rekening/kartu.\n"
                "2. Ganti PIN dan password m-banking, e-wallet, email, dan akun medsos terkait.\n"
                "3. Kalau kamu memasang file .apk: aktifkan mode pesawat, lalu hapus aplikasinya atau reset HP.\n"
                "4. Simpan bukti: screenshot chat, nomor, link, bukti transfer. Jangan hapus dulu.\n"
                "5. Laporkan.\n" + HOTLINES + "\n\nAku tidak bisa menjamin uang kembali, tapi makin cepat dilaporkan makin besar peluang penanganannya.")
