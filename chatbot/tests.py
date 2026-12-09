import pandas as pd
from chatbot import Chatbot
b = Chatbot()

# 1) Akurasi pipeline hibrida (ML + aturan) pada data uji tulisan tangan
h = pd.read_csv("data/hard_test.csv")
pred = [1 if b.analyze(t)["label"] != "aman" else 0 for t in h.text]   # waspada/bahaya = penipuan
acc = sum(int(p == l) for p, l in zip(pred, h.label)) / len(h)
print(f"Hibrida pada hard_test (n={len(h)}): akurasi {acc:.2f}")
for t, l, p in zip(h.text, h.label, pred):
    if l != p: print("  SALAH:", l, "->", p, "|", t[:70])

# 2) Skenario dialog
def say(sid, m):
    r = b.respond(m, sid); a = r["analysis"]
    print(f"\n> {m[:70]}\n[{a['label']+' '+str(a['score']) if a else '-'}] {r['reply'][:230].replace(chr(10),' | ')}\n   chips={r['quick_replies']}")
    return r
sid = say(None, "halo")["session_id"]
say(sid, "Selamat! Anda menang undian Shopee 50 juta, klaim di http://shopee-hadiah.top/klaim sebelum 1 jam lagi")
say(sid, "sudah")
say(sid, "apa itu OTP?")
say(sid, "Kode OTP Anda 482913. Jangan berikan kode OTP kepada siapa pun termasuk pihak bank.")
say(sid, "aku udah transfer 2 juta tadi ke nomor mama baru")
say(sid, "0812-3456-7788")
say(sid, "Bro, besok futsal jadi jam 4 ya, lapangan udah aku booking")
say(sid, "asdf")
