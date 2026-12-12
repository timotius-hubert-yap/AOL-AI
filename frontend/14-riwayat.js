
const rwList = document.getElementById('rw-list');
const historyTabs = document.getElementById('rw-tabs');

let semuaRiwayat = [];

function buatRiwayat(data) {
  rwList.innerHTML = '';

  if (data.length === 0) {
    rwList.textContent = 'Belum ada riwayat pengecekan.';
    return;
  }

  data.forEach(item => {
    const status = (item.result || '').toLowerCase();
    const aman = status.includes('aman') && !status.includes('waspada');
    const bahaya = status.includes('bahaya');

    const kelas = bahaya ? 'bahaya' : aman ? 'aman' : 'waspada';
    const ikon = bahaya ? 'circle-x' : aman ? 'shield-check' : 'triangle-alert';
    const label = bahaya ? 'Bahaya' : aman ? 'Aman' : 'Waspada';

    const row = document.createElement('a');
    row.href = '04-hasil.html#' + kelas;
    row.className = 'rw-row';
    row.dataset.status = kelas;

    const pill = document.createElement('span');
    pill.className = 'pill ' + kelas;

    const icon = document.createElement('i');
    icon.setAttribute('data-lucide', ikon);
    icon.className = 'ic-sm';

    pill.append(icon, document.createTextNode(' ' + label));

    const title = document.createElement('span');
    title.className = 'rw-title mono';
    title.textContent = item.target || 'Tidak diketahui';

    const meta = document.createElement('span');
    meta.className = 'rw-meta';

    const tanggal = item.checked_at
      ? new Date(item.checked_at.replace(' ', 'T')).toLocaleString('id-ID')
      : '-';

    meta.textContent = tanggal;

    const arrow = document.createElement('i');
    arrow.setAttribute('data-lucide', 'chevron-right');
    arrow.className = 'ic';

    row.append(pill, title, meta, arrow);
    rwList.appendChild(row);
  });

  if (window.lucide) lucide.createIcons();
}

function filterRiwayat(filter) {
  const hasil = filter === 'semua'
    ? semuaRiwayat
    : semuaRiwayat.filter(item => {
        const status = (item.result || '').toLowerCase();

        if (filter === 'bahaya') return status.includes('bahaya');
        if (filter === 'aman') {
          return status.includes('aman') && !status.includes('waspada');
        }

        return true;
      });

  buatRiwayat(hasil);
}

if (historyTabs) {
    historyTabs.querySelectorAll('.tab').forEach(button => {
        button.addEventListener('click', () => {
            historyTabs.querySelectorAll('.tab').forEach(tab => {
                tab.classList.remove('active');
            });

            button.classList.add('active');
            filterRiwayat(button.dataset.filter);
        });
    });
}

fetch('http://127.0.0.1:5000/api/history', {
  method: 'GET',
  credentials: 'include'
})
.then(response => {
  if (!response.ok) {
    throw new Error('Gagal mengambil riwayat. Silakan login kembali.');
  }
  return response.json();
})
.then(data => {
  semuaRiwayat = data.history || [];
  buatRiwayat(semuaRiwayat);
})
.catch(error => {
  console.error('Error riwayat:', error);
  rwList.textContent = error.message;
});
