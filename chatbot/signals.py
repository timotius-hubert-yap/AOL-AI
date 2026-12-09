"""Deteksi sinyal berbasis aturan + pemetaan ke taktik manipulasi psikologis.
Dipakai untuk (1) menjelaskan hasil ke pengguna dan (2) melengkapi skor model ML."""
import re

SHORTENERS = ("bit.ly","tinyurl.com","s.id","cutt.ly","t.ly","is.gd","rb.gy","shorturl.at","goo.gl")
RISKY_TLD = (".xyz",".top",".click",".icu",".site",".online",".buzz",".live",".work")
BRANDS = {"bca":"bca.co.id","bri":"bri.co.id","bni":"bni.co.id","mandiri":"bankmandiri.co.id","shopee":"shopee.co.id",
          "tokopedia":"tokopedia.com","dana":"dana.id","ovo":"ovo.id","gopay":"gopay.co.id","jne":"jne.co.id",
          "sicepat":"sicepat.com","pos":"posindonesia.co.id"}
URL_RE = re.compile(r"(?:https?://|www\.)?[a-z0-9][a-z0-9\-\.]*\.(?:[a-z]{2,})(?:/[^\s]*)?|(?:https?://)?\d{1,3}(?:\.\d{1,3}){3}[^\s]*", re.I)

# (id, taktik psikologis, penjelasan singkat untuk pengguna, bobot, pola regex)
RULES = [
 ("urgensi","Tekanan waktu (urgensi)","Pesan memaksa kamu bertindak cepat supaya tidak sempat berpikir.",0.18,
  r"\b(segera|sekarang juga|hari ini|1 jam|24 jam|malam ini|terakhir|kuota terbatas|buruan|urgent|darurat|batas waktu)\b"),
 ("otoritas","Otoritas palsu","Mengaku dari bank, OJK, polisi, atau kurir agar kamu menurut.",0.18,
  r"\b(pihak bank|petugas|customer service|ojk|bank indonesia|polisi|kominfo|bagian keamanan|admin resmi)\b"),
 ("takut","Menakut-nakuti","Ancaman blokir, penangkapan, atau data disebar untuk memicu panik.",0.22,
  r"\b(diblokir|dibekukan|ditangkap|disebar|nonaktif|dinonaktifkan|pencucian uang|jatuh tempo|denda)\b"),
 ("hadiah","Iming-iming hadiah","Hadiah atau untung besar memicu keserakahan dan rasa beruntung.",0.2,
  r"\b(selamat|pemenang|undian|hadiah|gratis|profit|keuntungan|tanpa risiko|komisi|bonus|cair)\b"),
 ("otp","Meminta data rahasia","OTP, PIN, atau password tidak boleh diberikan ke siapa pun, termasuk pihak bank.",0.35,
  r"\b(kirim|kirimkan|berikan|sebutkan|konfirmasi|masukkan)\b[^.]{0,40}\b(otp|pin|password|kata sandi|kode verifikasi|6 digit|ktp|cvv)\b|\b(otp|pin atm|cvv)\b[^.]{0,30}\b(ke|di)\b[^.]{0,20}\b(link|http|wa|nomor)"),
 ("uang","Meminta transfer atau pulsa","Permintaan uang mendadak lewat chat adalah ciri utama penipuan.",0.28,
  r"\b(transfer|tf|isi(?:kan)? pulsa|kirim uang|biaya administrasi|ongkos kirim hadiah|pajak hadiah|deposit|setor|pinjem|minjem)\b"),
 ("apk","File aplikasi (.apk)","File .apk dari pesan bisa mencuri data dan mengambil alih HP.",0.4,
  r"\.apk\b|\bunduh aplikasi\b|\binstal aplikasi\b"),
 ("nomor_baru","Mengaku keluarga ganti nomor","Modus 'ganti nomor' memanfaatkan rasa percaya pada keluarga.",0.3,
  r"\b(ganti nomor|nomor baru|hp (?:aku|gw|saya) (?:lagi )?rusak)\b"),
 ("rahasia","Meminta dirahasiakan","Penipu meminta kamu diam agar tidak ada yang mencegah.",0.2,
  r"\b(jangan bilang|rahasiakan|jangan kasih tahu)\b"),
]

def find_urls(text):
    out=[]
    for m in URL_RE.finditer(text):
        u=m.group(0).strip(".,)")
        if "." in u and not re.fullmatch(r"\d+(\.\d+)?", u) and not re.fullmatch(r"(?:ya|a|b)\.", u):
            out.append(u)
    return out

def host_of(u):
    return re.sub(r"^(?:https?://)","",u.lower()).split("/")[0].split(":")[0]

def analyze_url(u):
    """Kembalikan (bobot_risiko, daftar_alasan) untuk satu URL."""
    h=host_of(u); reasons=[]; w=0.0
    if h in SHORTENERS or any(h.endswith("."+s) for s in SHORTENERS):
        reasons.append(f"Link pendek ({h}) menyembunyikan tujuan sebenarnya."); w+=0.3
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}",h):
        reasons.append("Link memakai alamat IP, bukan nama situs resmi."); w+=0.45
    if any(h.endswith(t) for t in RISKY_TLD):
        reasons.append(f"Domain berakhiran '{h[h.rfind('.'):]}' sering dipakai situs palsu."); w+=0.3
    if u.lower().startswith("http://"):
        reasons.append("Tidak memakai HTTPS."); w+=0.1
    for b,official in BRANDS.items():
        if re.search(rf"(^|[.\-]){b}([.\-]|$)",h) and not (h==official or h.endswith("."+official)):
            reasons.append(f"Domain meniru merek '{b.upper()}' tapi bukan situs resminya."); w+=0.45; break
    if h.count("-")>=2: reasons.append("Nama domain panjang dengan banyak tanda hubung."); w+=0.1
    if re.search(r"(login|verif|update|klaim|hadiah|amankan|konfirmasi)",u.lower()):
        reasons.append("Alamat mengandung kata pancingan (login, verifikasi, klaim, dll)."); w+=0.15
    return min(w,1.0), reasons

NEG_RE = re.compile(r"\b(jangan|tidak akan pernah|tidak pernah|never|do not)\b[^.]{0,70}")

def analyze_text(text):
    t=text.lower(); sig=[]; w=0.0
    for rid,tactic,expl,wt,pat in RULES:
        # klausa larangan ("jangan berikan kode OTP...") bukan permintaan data -> diabaikan untuk aturan OTP/uang
        target = NEG_RE.sub(" ",t) if rid in ("otp","uang") else t
        if re.search(pat,target):
            sig.append({"id":rid,"tactic":tactic,"explanation":expl}); w+=wt
    url_reasons=[]; uw=0.0
    for u in find_urls(text):
        a,r=analyze_url(u); uw=max(uw,a); url_reasons+=r
    for r in url_reasons: sig.append({"id":"url","tactic":"Link mencurigakan","explanation":r})
    return min(1.0,w+uw), sig
