/* ===== 03-cek.html ===== */
// Pilih metode input (halaman cek)
document.querySelectorAll('.opt').forEach(function (btn) {
  btn.addEventListener('click', function () {
    document.querySelectorAll('.opt').forEach(function (o) { o.classList.remove('active'); });
    btn.classList.add('active');
  });
});

// Layar loading (halaman cek)
var btnAnalisis = document.getElementById('btn-analisis');
if (btnAnalisis) {
  var loading = document.getElementById('loading');
  var steps = document.querySelectorAll('.step');
  var timers = [];

  btnAnalisis.addEventListener('click', function () {
    loading.classList.add('show');
    steps.forEach(function (s, i) { s.className = 'step' + (i === 0 ? ' current' : ''); });

    [900, 1800, 2700].forEach(function (ms, i) {
      timers.push(setTimeout(function () {
        steps[i].className = 'step done';
        steps[i + 1].className = 'step current';
      }, ms));
    });
    timers.push(setTimeout(function () { window.location.href = '04-hasil.html'; }, 3800));
  });

  document.getElementById('ld-close').addEventListener('click', function () {
    timers.forEach(clearTimeout);
    timers = [];
    loading.classList.remove('show');
  });
}


/* ===== 04-hasil.html ===== */
// Halaman hasil analisis
var hasilEl = document.getElementById('hasil');
if (hasilEl) {
  function ikon(nama, kelas) {
    return nama ? '<i data-lucide="' + nama + '" class="' + kelas + '"></i>' : '';
  }

  var DATA = {
    bahaya: {
      badgeIcon: 'circle-x', badge: 'Bahaya', label: 'Kemungkinan penipuan',
      skor: '92/100', target: 'bit.ly/hadiah-gratis…',
      btn1: { text: 'Blokir &amp; Laporkan', icon: 'ban', href: '08-laporkan.html' },
      btn2: { text: 'Tanya chatbot AI', icon: 'bot', href: '05-chatbot.html' },
      alasan: [
        { t: 'Bahasa mendesak: "segera", "hari ini terakhir".', d: 'Taktik manipulasi urgensi palsu agar kamu panik.' },
        { t: 'Link pendek mengarah ke domain yang baru dibuat.' },
        { t: 'Mengaku instansi resmi, memakai nomor pribadi.', d: 'Memanfaatkan otoritas palsu untuk memicu rasa takut.' }
      ],
      saranIcon: 'shield', saran: 'Jangan klik link dan jangan kirim OTP. Blokir pengirim lalu laporkan.'
    },
    waspada: {
      badgeIcon: 'triangle-alert', badge: 'Waspada', label: 'Perlu diverifikasi',
      skor: '55/100', target: '+62 812-xxxx-3321',
      btn1: { text: 'Verifikasi lewat kanal resmi', icon: 'badge-check', href: '08-laporkan.html' },
      btn2: { text: 'Tanya chatbot AI', icon: 'bot', href: '05-chatbot.html' },
      alasan: [
        { t: 'Pengirim belum pernah dilaporkan.' },
        { t: 'Ada permintaan data pribadi sebelum layanan diproses.' },
        { t: 'Domain link tidak cocok dengan nama instansi.' }
      ],
      saranIcon: 'clipboard-list', saran: 'Hubungi instansi lewat kanal resmi sebelum merespons.'
    },
    aman: {
      badgeIcon: 'shield-check', badge: 'Aman', label: 'Tidak ditemukan indikasi',
      skor: '12/100', target: 'tokopedia.com',
      btn1: { text: 'Selesai', icon: '', href: '02-beranda.html' },
      btn2: { text: 'Simpan ke riwayat', icon: '', href: '07-riwayat.html' },
      alasan: [
        { t: 'Domain resmi dan sudah lama terdaftar.' },
        { t: 'Tidak ada bahasa mendesak atau ancaman.' },
        { t: 'Tidak meminta data sensitif seperti OTP atau PIN.' }
      ],
      saranIcon: 'circle-check', saran: 'Tetap waspada. Jangan bagikan OTP kepada siapa pun.'
    }
  };

  function tampil() {
  var kunci = location.hash.replace('#', '');
  if (!DATA[kunci]) { kunci = 'bahaya'; }
  var d = DATA[kunci];

  hasilEl.className = 'hasil ' + kunci;
  document.getElementById('h-badge').innerHTML = ikon(d.badgeIcon, 'ic-sm') + d.badge;
  document.getElementById('h-label').textContent = d.label;
  document.getElementById('h-skor').textContent = d.skor;
  document.getElementById('h-target').textContent = d.target;

  var b1 = document.getElementById('h-btn1');
  b1.innerHTML = ikon(d.btn1.icon, 'ic') + d.btn1.text;
  b1.href = d.btn1.href;
  var b2 = document.getElementById('h-btn2');
  b2.innerHTML = ikon(d.btn2.icon, 'ic') + d.btn2.text;
  b2.href = d.btn2.href;

  document.getElementById('h-alasan').innerHTML = d.alasan.map(function (a, i) {
    return '<li><span class="num">' + (i + 1) + '</span><div><strong>' + a.t + '</strong>' +
           (a.d ? '<small>' + a.d + '</small>' : '') + '</div></li>';
  }).join('');

  document.getElementById('h-saran-icon').innerHTML = ikon(d.saranIcon, 'ic');
  document.getElementById('h-saran').textContent = d.saran;

  lucide.createIcons();
  }

  tampil();
  window.addEventListener('hashchange', tampil);
}


/* ===== 05-chatbot.html ===== */
// Halaman chatbot (balasan contoh, nanti disambung ke chatbot Orlando)
var chatMsgs = document.getElementById('chat-msgs');
if (chatMsgs) {
  var chatText = document.getElementById('chat-text');
  var chips = document.getElementById('chips');

  function tambahPesan(teks, jenis) {
    var el = document.createElement('div');
    el.className = 'msg ' + jenis;
    el.textContent = teks;
    chatMsgs.appendChild(el);
    chatMsgs.scrollTop = chatMsgs.scrollHeight;
  }

  function balasan(teks) {
    var t = teks.toLowerCase();
    if (t === 'sudah') { return 'Segera hubungi bank lewat nomor resmi di kartu kamu, minta blokir akses, lalu ganti PIN dan password.'; }
    if (t === 'belum') { return 'Bagus. Jangan berikan kode apa pun, tutup telepon, lalu blokir nomor tersebut.'; }
    if (t === 'tidak yakin') { return 'Anggap saja sudah terjadi, demi aman. Hubungi bank lewat kanal resmi untuk memastikan.'; }
    return 'Terima kasih sudah bercerita. Ceritakan sedikit lebih detail supaya aku bisa membantu menilainya.';
  }

  function kirim(teks) {
    teks = teks.trim();
    if (!teks) { return; }
    if (chips) { chips.style.display = 'none'; }
    tambahPesan(teks, 'user');
    chatText.value = '';
    setTimeout(function () { tambahPesan(balasan(teks), 'bot'); }, 700);
  }

  document.getElementById('chat-send').addEventListener('click', function () { kirim(chatText.value); });
  chatText.addEventListener('keydown', function (e) { if (e.key === 'Enter') { kirim(chatText.value); } });
  document.querySelectorAll('.chip').forEach(function (c) {
    c.addEventListener('click', function () { kirim(c.textContent); });
  });
}


/* ===== 06-edukasi.html ===== */
// Halaman edukasi: filter kartu berdasarkan tab
var tabsEl = document.getElementById('tabs');
if (tabsEl) {
  var tabs = document.querySelectorAll('.tab');
  var kartu = document.querySelectorAll('.edu-card');

  tabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      tabs.forEach(function (t) { t.classList.remove('active'); });
      tab.classList.add('active');

      var f = tab.getAttribute('data-filter');
      kartu.forEach(function (k) {
        var cocok = f === 'semua' || k.getAttribute('data-kategori').indexOf(f) !== -1;
        k.style.display = cocok ? 'flex' : 'none';
      });
    });
  });
}


/* ===== 07-riwayat.html ===== */
// Halaman riwayat: filter berdasarkan tab
var rwTabs = document.getElementById('rw-tabs');
if (rwTabs) {
  var rwBtns = rwTabs.querySelectorAll('.tab');
  var rwRows = document.querySelectorAll('.rw-row');

  rwBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      rwBtns.forEach(function (b) { b.classList.remove('active'); });
      btn.classList.add('active');

      var f = btn.getAttribute('data-filter');
      rwRows.forEach(function (row) {
        var s = row.getAttribute('data-status');
        var tampil = f === 'semua' || s === f || (f === 'bahaya' && s === 'waspada');
        row.style.display = tampil ? 'flex' : 'none';
      });
    });
  });
}


/* ===== 08-laporkan.html ===== */
// Halaman laporkan: pilih jenis laporan
var segEl = document.getElementById('seg');
if (segEl) {
  var segBtns = segEl.querySelectorAll('.seg-btn');
  segBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      segBtns.forEach(function (b) { b.classList.remove('active'); });
      btn.classList.add('active');
    });
  });
}
