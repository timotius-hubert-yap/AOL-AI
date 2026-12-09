"""Ekstraksi fitur URL (untuk model phishing) + daftar domain resmi."""
import math, re
from urllib.parse import urlparse
from signals import SHORTENERS, RISKY_TLD

# Domain resmi (whitelist). Perluas dan verifikasi sendiri sebelum dipakai di produksi.
OFFICIAL = {
 "bca":["bca.co.id","klikbca.com"], "bri":["bri.co.id","bri.id"], "bni":["bni.co.id"], "mandiri":["bankmandiri.co.id"],
 "shopee":["shopee.co.id","shopee.com"], "tokopedia":["tokopedia.com"], "dana":["dana.id"], "ovo":["ovo.id"],
 "gopay":["gopay.co.id","gojek.com"], "jne":["jne.co.id"], "sicepat":["sicepat.com"], "lazada":["lazada.co.id"],
 "bukalapak":["bukalapak.com"], "telkomsel":["telkomsel.com"], "traveloka":["traveloka.com"], "pos":["posindonesia.co.id"],
}
OFFICIAL_DOMAINS = {d for v in OFFICIAL.values() for d in v}
FREE_HOST = (".000webhostapp.com",".blogspot.com",".weebly.com",".netlify.app",".vercel.app",".github.io",".pages.dev",
             ".web.app",".herokuapp.com",".wixsite.com",".webflow.io")
KW = ("login","verif","update","klaim","hadiah","amankan","konfirmasi","secure","akun","bonus","gratis","promo","apk",
      "bayar","tagihan","bantuan","undian","blokir","reset","signin","cekresi","lacak")
SECOND_LEVEL = {"co","ac","go","or","web","my","sch","net","com"}
FEATURE_NAMES = ["url_len","host_len","path_len","dots_host","hyphens_host","digits_host","digit_ratio_host","has_ip","has_at",
 "https","shortener","risky_tld","subdomains","punycode","n_keywords","brand_mismatch","official_in_url_not_host","typo_brand",
 "query_params","host_entropy","longest_label","path_depth","free_hosting","is_official"]

def _lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j-1] + 1, prev[j-1] + (ca != cb)))
        prev = cur
    return prev[-1]

def _entropy(s):
    if not s: return 0.0
    return -sum(s.count(c)/len(s) * math.log2(s.count(c)/len(s)) for c in set(s))

def parse(url):
    u = url.strip()
    scheme = re.match(r"^([a-z][a-z0-9+.\-]*)://", u, re.I)
    p = urlparse(u if scheme else "http://" + u)
    host = (p.hostname or "").lower()
    return u, (scheme.group(1).lower() if scheme else None), host, p

def registered_domain(host):
    l = host.split(".")
    if len(l) >= 3 and len(l[-1]) == 2 and l[-2] in SECOND_LEVEL:
        return ".".join(l[-3:])
    return ".".join(l[-2:]) if len(l) >= 2 else host

def is_official(url):
    _, _, host, p = parse(url)
    return registered_domain(host) in OFFICIAL_DOMAINS and "@" not in p.netloc

def extract(url):
    u, scheme, host, p = parse(url)
    low = u.lower(); reg = registered_domain(host)
    tokens = [t for t in re.split(r"[.\-_]", host) if t]
    is_ip = bool(re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host))
    off = reg in OFFICIAL_DOMAINS
    brand_in_host = any(b in tokens or (len(b) >= 4 and b in host) for b in OFFICIAL)
    typo = any(len(t) >= 5 and t != b and len(b) >= 5 and _lev(t, b) == 1 for t in tokens for b in OFFICIAL)
    off_in_url = any(d in low for d in OFFICIAL_DOMAINS) and not off
    labels = host.split(".")
    digits = sum(c.isdigit() for c in host)
    f = [len(u), len(host), len(p.path or ""), host.count("."), host.count("-"), digits, digits/max(len(host),1), int(is_ip),
         int("@" in p.netloc), 1.0 if scheme == "https" else (0.0 if scheme == "http" else 0.5),
         int(host in SHORTENERS or any(host.endswith("." + s) for s in SHORTENERS)),
         int(any(host.endswith(t) for t in RISKY_TLD)), max(len(labels) - 2, 0), int("xn--" in host),
         sum(k in low for k in KW), int(brand_in_host and not off and not typo), int(off_in_url), int(typo),
         (p.query.count("&") + 1) if p.query else 0, _entropy(host), max((len(x) for x in labels), default=0),
         (p.path or "").count("/"), int(any(host.endswith(h) for h in FREE_HOST)), int(off and "@" not in p.netloc)]
    return f
