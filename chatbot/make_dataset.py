"""Membuat dataset SINTETIS awal (data/dataset.csv) dan data uji tulisan tangan (data/hard_test.csv).

PENTING: dataset ini hanya titik awal supaya pipeline bisa jalan. Akurasi dari data sintetis TIDAK
boleh dipakai sebagai klaim di laporan. Kumpulkan dan beri label pesan nyata (anonimkan nomor/nama),
lalu simpan di data/dataset_real.csv (kolom: text,label ; label 1=penipuan, 0=sah).
"""
import random, csv
random.seed(42)
R = random.choice

amt = lambda: R(["500 ribu","1 juta","2,5 juta","10 juta","50 juta","100 juta"])
url = lambda: R(["bit.ly/klaim-hadiah","s.id/cek-paket","tinyurl.com/verif-akun","cutt.ly/bantuan-sosial","http://bca-verifikasi.xyz/login","http://shopee-hadiah.top/klaim","https://dana-update.click/akun","http://192.168.4.21/bri/login","t.ly/promo-gratis"])
num = lambda: R(["0812-3456-7788","0857-1122-3344","+62 896-5544-3322","0821-9988-7766"])
bank = lambda: R(["BCA","BRI","BNI","Mandiri","Dana","OVO","GoPay"])
kurir = lambda: R(["JNE","J&T","SiCepat","Pos Indonesia","Anteraja"])
brand = lambda: R(["Shopee","Tokopedia","Telkomsel","Indosat","BCA","Gojek","Lazada"])
dl = lambda: R(["hari ini","1 jam lagi","malam ini","24 jam","jam 17.00 hari ini"])
op = lambda: R(["","","Selamat! ","PENTING: ","Yth. Nasabah, ","Halo kak, ","INFO: "])

SCAM = [
 lambda: f"{op()}Anda terpilih sebagai pemenang undian {brand()} senilai Rp{amt()}. Klaim hadiah sekarang di {url()} sebelum {dl()}.",
 lambda: f"{op()}Akun {bank()} Anda diblokir sementara karena aktivitas mencurigakan. Segera verifikasi data dan kirim kode OTP di {url()} atau hubungi {num()} dalam {dl()}.",
 lambda: f"{op()}Paket {kurir()} Anda tertahan karena alamat tidak lengkap. Unduh aplikasi {kurir()}.apk di {url()} untuk konfirmasi.",
 lambda: f"{R(['Mah','Pah','Ma','Bun'])}, ini aku ganti nomor baru ya. Tolong transfer Rp{amt()} dulu ke rekening temanku, urgent banget, nanti aku ganti. Jangan bilang siapa-siapa.",
 lambda: f"{op()}Dapatkan profit {R(['5','10','20'])}% per hari dengan investasi {R(['kripto','saham AI','emas digital'])}, modal Rp{amt()}, tanpa risiko. Daftar di {url()}, kuota terbatas {dl()}.",
 lambda: f"Dibutuhkan part time admin online, gaji Rp{amt()} per minggu, tanpa pengalaman. Chat WA {num()}, bayar biaya administrasi Rp{R(['150 ribu','250 ribu'])} dulu.",
 lambda: f"Pinjaman Anda sudah jatuh tempo. Jika tidak dibayar {dl()}, data Anda akan disebar ke seluruh kontak. Hubungi {num()} sekarang.",
 lambda: f"Undangan pernikahan digital kami. Silakan buka file Undangan_{R(['Rina','Dimas','Sari'])}.apk untuk melihat detail acara.",
 lambda: f"{op()}Bantuan sosial {R(['PKH','BLT','Kartu Prakerja'])} cair. Kirim foto KTP, nomor rekening, dan PIN ATM ke {num()} agar dana segera masuk.",
 lambda: f"Kami dari {R(['OJK','Bank Indonesia','Polisi Siber','Kominfo'])}. Rekening Anda terkait kasus pencucian uang. Segera transfer dana ke rekening aman atau Anda akan ditangkap {dl()}.",
 lambda: f"Selamat, nomor Anda mendapat hadiah {R(['mobil','motor','umroh','iPhone'])} dari {brand()}. Hubungi {num()} dan siapkan biaya pajak hadiah Rp{R(['500 ribu','1 juta'])}.",
 lambda: f"{op()}Kartu kredit Anda akan dinonaktifkan. Konfirmasi PIN dan kode OTP sekarang melalui {url()} agar tetap aktif.",
]
OK = [
 lambda: f"Transaksi kartu debit Anda sebesar Rp{amt()} di {R(['Indomaret','Alfamart','Gramedia'])} berhasil. Jangan berikan kode OTP kepada siapa pun termasuk pihak bank.",
 lambda: f"Paket Anda dengan resi {R(['JP','JT','SC'])}{random.randint(10**9,10**10)} sedang dalam pengiriman dan tiba {R(['besok','lusa','hari ini'])}. Lacak melalui aplikasi resmi.",
 lambda: f"Besok jadi ketemu jam {R(['9','10','13','15'])}? Aku udah di {R(['kampus','kafe','lobi','perpus'])} ya.",
 lambda: f"Tugas {R(['AI','Basis Data','Statistika'])} dikumpulkan hari {R(['Senin','Rabu','Jumat'])} ya, jangan lupa bawa laptop.",
 lambda: f"Kode OTP Anda {random.randint(100000,999999)}. Berlaku 5 menit. Jangan bagikan kode ini ke siapa pun.",
 lambda: f"Diskon {R(['10','20','30'])}% untuk pembelian di aplikasi hari ini. Syarat dan ketentuan berlaku.",
 lambda: f"Tagihan listrik bulan ini Rp{R(['350 ribu','420 ribu','610 ribu'])}. Bayar lewat kanal resmi sebelum tanggal {R(['20','25','28'])}.",
 lambda: f"Meeting dipindah ke jam {R(['10','14','16'])}, tautan Zoom sudah dikirim lewat email kampus.",
 lambda: f"{R(['Mah','Pah','Ma'])}, aku pulang telat ya, ada kerja kelompok. Nanti kabari kalau udah sampai rumah.",
 lambda: f"Terima kasih sudah berbelanja. Pesanan #{random.randint(1000,9999)} sedang disiapkan penjual dan akan segera dikirim.",
 lambda: f"Reminder: jadwal kontrol dokter Anda hari {R(['Selasa','Kamis','Sabtu'])} pukul {R(['9','11','14'])}. Balas YA untuk konfirmasi.",
 lambda: f"Selamat ulang tahun! Semoga sehat dan sukses selalu. Nanti makan-makan bareng ya.",
]
rows=set()
for _ in range(2500):
    rows.add((R(SCAM)(),1)); rows.add((R(OK)(),0))
rows=list(rows); random.shuffle(rows)
with open("data/dataset.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["text","label"]); w.writerows(rows)

# Data uji tulisan tangan dengan gaya berbeda dari template (lebih sulit)
HARD=[
 ("kak paketnya nyangkut di gudang, tolong klik link ini buat update alamat biar bisa dikirim ulang https://bit.ly/3xYz",1),
 ("Akun shopee kamu terdeteksi login dari perangkat baru. Kalo bukan kamu segera amankan akun di shopee-amankan.top",1),
 ("bro gw lagi kepepet, bisa pinjem 2jt dulu ga? tf ke rek temen gw aja ya, hp gw lagi rusak ini nomor baru",1),
 ("Dapatkan pinjaman cepat 20 juta tanpa jaminan, cair 5 menit, cukup kirim foto KTP dan selfie ke WA ini",1),
 ("Anda mendapat undangan grup kerja online dengan komisi harian Rp500.000, depositkan Rp200.000 untuk aktivasi akun",1),
 ("Nasabah yth, mohon update aplikasi mobile banking Anda melalui file .apk berikut agar tetap dapat bertransaksi",1),
 ("Saya dari bagian keamanan bank, tolong sebutkan 6 digit kode yang masuk ke HP Anda untuk membatalkan transaksi mencurigakan",1),
 ("Pajak NPWP Anda bermasalah, segera login dan perbarui data di pajak-online-id.xyz atau akun diblokir",1),
 ("Order kamu sudah sampai ya kak, tolong klik link ini buat konfirmasi terima paket agar saldo cair http://t.ly/terima",1),
 ("Hadiah 10 juta menunggu kamu, tinggal isi data dan bayar ongkos kirim hadiah 50rb",1),
 ("Pembayaran Anda sebesar Rp125.000 telah kami terima. Terima kasih telah menggunakan layanan kami.",0),
 ("Hai, rapat divisi besok jam 9 di ruang 3B ya, tolong siapkan laporan mingguan.",0),
 ("Kode verifikasi akun Anda adalah 482913. Jangan berikan kepada siapa pun, tim kami tidak akan pernah memintanya.",0),
 ("Bang, nanti sore jadi futsal ga? Lapangannya udah aku booking jam 4.",0),
 ("Promo akhir pekan: gratis ongkir minimum belanja Rp100.000 di aplikasi. Berlaku sampai Minggu.",0),
 ("Tagihan internet Anda bulan ini sudah terbit. Cek rincian di aplikasi resmi atau datang ke gerai terdekat.",0),
 ("Aku udah transfer uang kos tadi pagi ya bu, bukti transfernya aku kirim lewat WA.",0),
 ("Pengumuman: perkuliahan Artificial Intelligence minggu ini dilakukan secara daring, tautan ada di LMS.",0),
 ("Pesanan Anda telah tiba di titik pengambilan. Tunjukkan kode pengambilan di aplikasi kepada petugas.",0),
 ("Ma, tadi aku ketemu dosen, tugasnya diperpanjang sampai Jumat. Doain lancar ya.",0),
]
with open("data/hard_test.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["text","label"]); w.writerows(HARD)
print(len(rows),"baris sintetis;",len(HARD),"baris uji tulisan tangan")
