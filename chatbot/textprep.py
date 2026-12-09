"""Normalisasi teks (dipisah supaya model .joblib bisa dimuat dari modul mana pun)."""
import re

def normalize(t):
    t=str(t).lower()
    t=re.sub(r"(https?://|www\.)\S+|\b[a-z0-9\-]+\.(?:com|id|co\.id|xyz|top|click|me|ly|io)\S*"," urltoken ",t)
    t=re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\S*"," urltoken ",t)
    t=re.sub(r"(\+62|0)8[\d\-\s]{8,14}"," nomortoken ",t)
    t=re.sub(r"\d+"," 0 ",t)
    return re.sub(r"\s+"," ",t).strip()
