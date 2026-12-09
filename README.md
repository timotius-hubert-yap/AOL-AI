# CekDulu Chatbot AI (backend + demo UI)

Chatbot pendeteksi penipuan online berbahasa Indonesia: model machine learning + deteksi taktik manipulasi + alur dialog.

## Menjalankan
```bash
pip install -r requirements.txt
python make_dataset.py     # dataset sintetis awal (sekali saja)
python train.py            # melatih model + mencetak metrik -> model/scam_model.joblib
python app.py              # server di http://localhost:5000  (demo chat di "/")
python tests.py            # uji skenario dialog + uji hibrida
```

## Menyambung ke frontend kalian
Frontend cukup memanggil satu endpoint:

```js
const r = await fetch("http://localhost:5000/api/chat", {
  method: "POST", headers: {"Content-Type": "application/json"},
  body: JSON.stringify({ message: "teks pengguna", session_id: sid })   // sid = null pada pesan pertama
});
const d = await r.json();
// d.session_id      -> simpan dan kirim lagi di pesan berikutnya
// d.reply           -> teks balasan bot
// d.quick_replies   -> daftar tombol cepat (["Sudah","Belum"], dst)
// d.analysis        -> null, atau { label: "aman|waspada|bahaya", score: 0-100, signals: [...] }
```
`POST /api/analyze` `{ "text": "..." }` hanya mengembalikan hasil analisis (untuk layar "Hasil analisis").
Kalau frontend di HP/emulator, ganti `localhost` dengan IP laptop.

## Cara kerja
1. **Model ML:** TF-IDF (kata 1-2 gram + karakter 3-5 gram) -> Logistic Regression -> probabilitas penipuan (`train.py`).
2. **Sinyal aturan (`signals.py`):** urgensi, otoritas palsu, rasa takut, iming-iming hadiah, permintaan OTP/PIN, permintaan transfer, file .apk, modus "ganti nomor", plus pemeriksaan link (link pendek, IP, TLD berisiko, meniru merek). Setiap sinyal dipetakan ke taktik psikologis, sesuai tema Digital Psychology.
3. **Skor hibrida:** `0.65 x probabilitas ML + 0.35 x skor aturan`; permintaan OTP/APK otomatis minimal 80. Label: <35 aman, 35-64 waspada, >=65 bahaya.
4. **Dialog (`chatbot.py`):** sapaan, edukasi modus, analisis pesan/link, pertanyaan lanjutan ("apakah sudah klik/kirim?"), panduan darurat korban, cara melapor.

## Modul analisis (link, gambar, nomor)
| Input | File | Metode | Endpoint |
|---|---|---|---|
| Teks pesan | `chatbot.py`, `train.py` | TF-IDF + Logistic Regression + aturan taktik manipulasi | `/api/chat`, `/api/analyze` |
| Link | `urlfeat.py`, `url_model.py`, `train_url.py` | 24 fitur URL -> Random Forest + aturan + whitelist domain resmi | `/api/check-url` |
| Gambar | `ocr.py` | OCR Tesseract (ind+eng) + baca QR (OpenCV) -> teks/link masuk ke alur di atas | `/api/analyze-image` (multipart, field `image`) |
| Nomor | `phone.py` | Normalisasi + sinyal lemah + basis data laporan SQLite (jumlah laporan) | `/api/check-number`, `/api/report-number` |

Skor akhir pesan = nilai tertinggi dari komponen teks, link, dan nomor. Untuk gambar: OCR dulu, lalu hasil teksnya dianalisis seperti pesan biasa.

**Persiapan OCR:** pasang Tesseract di OS (Ubuntu: `sudo apt install tesseract-ocr tesseract-ocr-ind`; Windows: installer Tesseract, lalu set `TESSERACT_CMD` ke lokasi `tesseract.exe`). Tanpa paket `ind`, kode otomatis memakai `eng`.

**Latih model link:** `python make_url_dataset.py && python train_url.py` (data nyata: `data/url_real.csv`, kolom `url,label`).

**Basis data nomor:** dibuat otomatis di `data/reports.db`. `data/reported_demo.csv` berisi nomor FIKTIF untuk demo, hapus saat memakai data nyata. Fitur lapor perlu moderasi (batasi spam, minta beberapa pelapor berbeda) sebelum dipakai publik.

**Uji:** `python tests_modules.py` (link, nomor, OCR terang/gelap, QR, API).

**Keterbatasan:** OCR bisa salah pada gambar buram; AI tidak bisa memastikan screenshot asli atau sudah diedit; nomor tanpa laporan bukan berarti aman; whitelist domain resmi harus kalian verifikasi dan lengkapi.

## PENTING untuk laporan dan penilaian
- **Akurasi 100% di `train.py` TIDAK valid untuk klaim di laporan.** Dataset awal dibuat dari template (sintetis), jadi model hanya "menghafal template". Angka itu hanya bukti pipeline berjalan.
- Hal yang sama berlaku untuk model link (`data/url_dataset.csv` sintetis): hasil 99,8% hold-out dan 100% pada 26 URL uji tidak boleh diklaim. Fitur terpenting model (`path_len`) menunjukkan model mengikuti pola buatan generator. Pakai dataset phishing nyata (PhishTank/UCI, cek lisensi).
- Uji tulisan tangan (`data/hard_test.csv`, 20 contoh) menghasilkan akurasi 95%, tetapi jumlahnya terlalu sedikit untuk klaim 85% di rubrik.
- **Yang harus kalian lakukan:** kumpulkan pesan penipuan dan pesan biasa yang NYATA (anonimkan nomor/nama, minta izin bila dari orang lain), beri label, simpan di `data/dataset_real.csv` (kolom `text,label`; 1 = penipuan, 0 = sah), lalu jalankan `python train.py` lagi. Laporkan accuracy, precision, recall, F1, dan confusion matrix dari data nyata itu, dan tulis keterbatasannya (false positive/negative, bias bahasa/slang).
- Nomor telepon tidak bisa dinilai dari angkanya saja tanpa basis data laporan. Bot mengarahkan ke kanal resmi. Verifikasi sendiri nama kanal dan nomor resmi sebelum dicantumkan di aplikasi.
- Isi **AI Use Declaration Form** dengan jujur, termasuk bahwa kode ini dibuat dengan bantuan AI. Pelajari dan pahami tiap file sebelum presentasi.

## Struktur
```
app.py          API Flask          chatbot.py   dialog + skor hibrida
signals.py      aturan & link      textprep.py  normalisasi teks
train.py        pelatihan/evaluasi make_dataset.py  data sintetis awal
tests.py        uji                static/index.html  demo chat
model/          hasil model & metrics.json   data/  dataset
```

## Struktur (tambahan)
```
urlfeat.py url_model.py train_url.py make_url_dataset.py   modul link
phone.py data/reported_demo.csv                            modul nomor
ocr.py                                                     modul gambar/QR
tests_modules.py                                           uji modul baru
```
