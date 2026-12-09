"""Uji modul baru: link, nomor, OCR screenshot, QR, dan endpoint API."""
import io, pandas as pd
from PIL import Image, ImageDraw, ImageFont
from url_model import check_url
from phone import check_number, report_number
from chatbot import Chatbot

def make_chat_png(lines, dark=False, w=900):
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
    bg, fg = ((18, 27, 34), (230, 230, 230)) if dark else ((255, 255, 255), (20, 20, 20))
    img = Image.new("RGB", (w, 70 + 60 * len(lines)), bg); d = ImageDraw.Draw(img)
    for i, t in enumerate(lines): d.text((30, 30 + 60 * i), t, font=f, fill=fg)
    b = io.BytesIO(); img.save(b, "PNG"); return b.getvalue()

# 1) Model URL (hibrida) pada data uji tulisan tangan
h = pd.read_csv("data/url_hard_test.csv")
pred = [int(check_url(u)["label"] != "aman") for u in h.url]
print(f"[URL] hibrida pada url_hard_test (n={len(h)}): akurasi {sum(int(p==l) for p,l in zip(pred,h.label))/len(h):.2f}")
for u, l, p in zip(h.url, h.label, pred):
    if l != p: print("   SALAH:", l, "->", p, u)
for u in ["https://www.bca.co.id/id/", "http://bca-verifikasi.xyz/login", "bit.ly/abc123"]:
    r = check_url(u); print("   ", u, "->", r["label"], r["score"], r["reasons"][:1])

# 2) Nomor + laporan
print("[NOMOR]", check_number("08120000001")["label"], check_number("08120000001")["reports"])
print("   sebelum lapor:", check_number("0899 1234 5678")["label"]); [report_number("0899 1234 5678", "kurir palsu") for _ in range(3)]
print("   sesudah 3 laporan:", check_number("0899 1234 5678")["label"], check_number("0899 1234 5678")["score"])

# 3) OCR screenshot + QR
b = Chatbot()
img = make_chat_png(["Halo kak, paket JNE Anda tertahan.", "Segera unduh aplikasi JNE.apk di", "http://jne-lacak-paket.click/resi", "dalam 1 jam atau paket dikembalikan."])
r = b.respond_image(img); print("\n[OCR terang]", r["analysis"]["label"] if r["analysis"] else None, r["analysis"]["score"] if r["analysis"] else "", "| conf", r.get("ocr_confidence"))
print("  ", r["reply"][:200].replace("\n", " | "))
r = b.respond_image(make_chat_png(["Pesan dari bank: kirim kode OTP Anda sekarang", "ke nomor 08120000001 agar akun tidak diblokir."], dark=True))
print("[OCR gelap]", r["analysis"]["label"] if r["analysis"] else None, r["analysis"]["score"] if r["analysis"] else "", "| teks:", r["extracted_text"][:70].replace("\n", " "))
try:
    import qrcode
    q = qrcode.make("http://bca-verifikasi.xyz/login").convert("RGB").resize((400, 400)); bio = io.BytesIO(); q.save(bio, "PNG")
    r = b.respond_image(bio.getvalue()); print("[QR]", r["qr"], "->", r["analysis"]["label"] if r["analysis"] else None)
except ImportError: print("[QR] lewati (pip install qrcode untuk uji)")

# 4) Chat: link, nomor saja, lapor nomor, API
for m in ["cek link ini http://tokopedla.com/promo-hadiah", "08120000001", "lapor nomor 0856 7777 8888 modus kurir palsu"]:
    x = b.respond(m); print("\n>", m, "\n  ", (x["analysis"] or {}).get("label"), "|", x["reply"][:170].replace("\n", " | "))
from app import app
c = app.test_client()
rv = c.post("/api/analyze-image", data={"image": (io.BytesIO(img), "chat.png")}, content_type="multipart/form-data")
print("\n[API] analyze-image", rv.status_code, rv.get_json()["analysis"]["label"])
print("[API] check-url", c.post("/api/check-url", json={"url": "https://www.shopee.co.id@promo.xyz/klaim"}).get_json()["label"],
      "| check-number", c.post("/api/check-number", json={"number": "+855 0000 0001"}).get_json()["label"],
      "| tanpa file", c.post("/api/analyze-image", data={}, content_type="multipart/form-data").status_code)
