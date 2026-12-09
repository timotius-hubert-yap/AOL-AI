"""Dataset URL SINTETIS awal (data/url_dataset.csv) + data uji tulisan tangan (data/url_hard_test.csv).
Seperti dataset pesan, akurasi dari data sintetis tidak valid untuk laporan. Ganti/tambah dengan data nyata
(mis. PhishTank / UCI Phishing Websites / daftar domain populer) di data/url_real.csv (kolom: url,label)."""
import random, csv, string
random.seed(7); R = random.choice
slug = lambda: "-".join(random.choice(["promo","produk","berita","akun","kategori","pesanan","artikel","info","detail","panduan","kuliah","jadwal"]) for _ in range(random.randint(1,3)))
rid = lambda n=6: "".join(random.choice(string.ascii_lowercase+string.digits) for _ in range(n))
LEG = ["www.tokopedia.com","www.shopee.co.id","www.bca.co.id","klikbca.com","www.bankmandiri.co.id","www.bri.co.id","www.bni.co.id","www.kompas.com",
 "www.detik.com","www.youtube.com","github.com","id.wikipedia.org","www.google.com","binus.ac.id","zoom.us","www.instagram.com","www.tiktok.com",
 "www.gojek.com","www.traveloka.com","www.bukalapak.com","www.lazada.co.id","mail.google.com","docs.google.com","www.linkedin.com",
 "www.cnnindonesia.com","www.tempo.co","www.ojk.go.id","www.bps.go.id","www.pajak.go.id","ui.ac.id","itb.ac.id","ugm.ac.id","www.telkomsel.com","www.jne.co.id","dana.id"]
def legit():
    h=R(LEG); pre=R(["https://","https://","https://","http://",""])
    path=R(["", "/", f"/{slug()}", f"/{slug()}/{rid(8)}", f"/read/2025/{random.randint(1,12):02d}/{random.randint(1,28):02d}/{slug()}", f"/product/{random.randint(1000,99999)}/{random.randint(1000,99999)}"])
    q=R(["","","",f"?q={slug()}",f"?id={random.randint(1,9999)}&ref={rid(4)}"])
    return pre+h+path+q
BR=["bca","bri","bni","mandiri","shopee","tokopedia","dana","ovo","gopay","jne","sicepat","lazada","telkomsel"]
KWS=["verifikasi","klaim","hadiah","update","login","amankan","bantuan","promo","akun","bonus","cek-resi","konfirmasi"]
TLD=[".xyz",".top",".click",".icu",".site",".online",".buzz",".live",".work",".com",".net",".id"]
def typo(b):
    i=random.randrange(len(b)); k=random.choice(["swap","dup","sub"])
    if k=="dup": return b[:i]+b[i]+b[i:]
    if k=="sub": return b[:i]+random.choice("l1ie0")+b[i+1:]
    return b[:-1]+b[-1]+"a"
def phish():
    b=R(BR); k=R(KWS); pre=R(["http://","https://","https://","","http://"]); t=random.randint(0,9)
    if t==0: h=f"{b}-{k}{R(TLD)}"; path=R(["/login",f"/{k}",f"/{k}/{rid(5)}.php",""])
    elif t==1: h=f"{b}.co.id.{k}-{rid(4)}{R(TLD)}"; path=R(["/login","/verif",f"/{rid(6)}"])
    elif t==2: h=".".join(str(random.randint(1,254)) for _ in range(4)); path=f"/{b}/{R(['login','index'])}.php"
    elif t==3: return f"{R(['bit.ly','s.id','tinyurl.com','cutt.ly','t.ly','rb.gy'])}/{rid(7)}"
    elif t==4: h=f"secure-{k}-{b}-{rid(3)}{R(TLD[:7])}"; path=R(["/","/signin",f"/{k}"])
    elif t==5: h=f"{typo(b)}{R(['.com','.co.id','.id'])}"; path=R(["/promo","/login",f"/{k}"])
    elif t==6: h=f"{b}-{k}{R(['.000webhostapp.com','.vercel.app','.netlify.app','.weebly.com','.blogspot.com'])}"; path=R(["/","/login"])
    elif t==7: h=f"www.{b}.co.id@{rid(6)}{R(TLD[:7])}"; path=R(["/login",""])
    elif t==8: h=f"{k}.{b}{R(TLD[:7])}"; path=f"/{k}?id={random.randint(100,9999)}&ref={rid(5)}"
    else: h=f"{b}{random.randint(1,99)}-{k}{R(TLD[:7])}"; path=R(["/login","/apk/update.apk",f"/{k}"])
    return pre+h+path
rows=set()
for _ in range(4000): rows.add((legit(),0)); rows.add((phish(),1))
rows=list(rows); random.shuffle(rows)
with open("data/url_dataset.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["url","label"]); w.writerows(rows)
HARD=[
 ("https://www.cnnindonesia.com/nasional/20241105-abc-def",0),("https://shopee.co.id/product/12345/67890",0),
 ("https://docs.google.com/forms/d/e/1FAIpQLSdXyZ/viewform",0),("https://www.bi.go.id/id/",0),
 ("https://id.wikipedia.org/wiki/Bank_Central_Asia",0),("https://www.tokopedia.com/promo/harbolnas-2025",0),
 ("https://binus.ac.id/",0),("https://www.youtube.com/watch?v=dQw4w9WgXcQ",0),("https://www.kompas.com/tekno/read/2025/03/02/ai-penipuan",0),
 ("https://github.com/anthropics/anthropic-sdk-python",0),("https://www.bankmandiri.co.id/",0),("https://www.jne.co.id/id/tracking/trace",0),
 ("http://bri-klaimhadiah.xyz",1),("https://tokopedla.com/promo",1),("https://secure.dana-id.top/verifikasi",1),("http://bit.ly/3Xk9aB",1),
 ("https://www.mandiri.co.id.update-data.site/login",1),("http://103.55.12.7/shopee",1),("https://livin-mandiri.vercel.app/login",1),
 ("https://s.id/paketjne",1),("https://jne-lacak-paket.click/resi?id=123",1),("http://sicepat-ekspedisi.icu/cek",1),
 ("https://pajak-go-id.xyz/update",1),("https://prakerja-bantuan.top/daftar",1),("bca-mobile-update.buzz/login",1),
 ("https://www.shopee.co.id@promo-gratis.xyz/klaim",1),
]
with open("data/url_hard_test.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["url","label"]); w.writerows(HARD)
print(len(rows),"URL sintetis;",len(HARD),"URL uji tulisan tangan")
