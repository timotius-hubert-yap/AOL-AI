"""Analisis satu link: model ML (Random Forest) + aturan + whitelist domain resmi."""
import joblib
from urlfeat import extract, is_official
from signals import analyze_url

_model = None
def _m():
    global _model
    if _model is None: _model = joblib.load("model/url_model.joblib")
    return _model

def label_of(s): return "aman" if s < 0.35 else ("waspada" if s < 0.65 else "bahaya")

def check_url(url):
    ml = float(_m().predict_proba([extract(url)])[0][1])
    rule, reasons = analyze_url(url)
    score = 0.6 * ml + 0.4 * rule
    if rule >= 0.6: score = max(score, 0.8)          # meniru merek / pakai IP = sangat mencurigakan
    official = is_official(url)
    if official:
        score = min(score, 0.2); reasons = ["Domain termasuk daftar domain resmi (whitelist). Tetap periksa isi halamannya."]
    elif ml >= 0.5 and not reasons:
        reasons = ["Pola alamat link mirip situs phishing menurut model."]
    return {"url": url, "score": round(score, 3), "ml_probability": round(ml, 3), "rule_score": round(rule, 3),
            "label": label_of(score), "official_domain": official, "reasons": reasons}
