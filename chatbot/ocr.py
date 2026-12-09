"""OCR screenshot chat + pembacaan QR code. Butuh Tesseract (bahasa 'ind' + 'eng') terpasang di OS."""
import io, os
import numpy as np
from PIL import Image, ImageOps
import pytesseract
if os.getenv("TESSERACT_CMD"): pytesseract.pytesseract.tesseract_cmd = os.environ["TESSERACT_CMD"]
MAX_PIXELS = 25_000_000

def load_image(data):
    img = Image.open(io.BytesIO(data)); img.verify()
    img = Image.open(io.BytesIO(data))
    if img.width * img.height > MAX_PIXELS: raise ValueError("Gambar terlalu besar.")
    return img.convert("RGB")

def _prep(img):
    g = ImageOps.grayscale(img)
    if g.width < 1000: g = g.resize((g.width * 2, g.height * 2), Image.LANCZOS)
    if np.asarray(g).mean() < 110: g = ImageOps.invert(g)          # mode gelap (dark mode chat)
    return ImageOps.autocontrast(g)

def _read(g, lang):
    d = pytesseract.image_to_data(g, lang=lang, config="--psm 6", output_type=pytesseract.Output.DICT)
    conf = [float(c) for w, c in zip(d["text"], d["conf"]) if w.strip() and float(c) >= 0]
    text = pytesseract.image_to_string(g, lang=lang, config="--psm 6").strip()
    return text, (sum(conf) / len(conf) if conf else 0.0)

def extract_text(img):
    g = _prep(img)
    try: return _read(g, "ind+eng")
    except pytesseract.TesseractError: return _read(g, "eng")        # paket bahasa 'ind' belum terpasang

def decode_qr(img):
    try:
        import cv2
    except ImportError:
        return []
    arr = cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR); det = cv2.QRCodeDetector(); out = []
    try:
        ok, info, _, _ = det.detectAndDecodeMulti(arr)
        if ok: out = [s for s in info if s]
    except Exception: pass
    if not out:
        s, _, _ = det.detectAndDecode(arr)
        if s: out = [s]
    return out

def read_image(data):
    img = load_image(data); text, conf = extract_text(img)
    return {"text": text, "ocr_confidence": round(conf, 1), "qr": decode_qr(img)}
