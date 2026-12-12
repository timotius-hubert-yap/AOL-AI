
(function () {
    const deleteButton = document.querySelector('.pg-delete');

    if (!deleteButton) return;

    deleteButton.addEventListener('click', function () {
        const yakin = confirm(
            'Apakah kamu yakin ingin menghapus semua riwayat, laporan, dan pengaturan akun? Data yang dihapus tidak bisa dikembalikan.'
        );

        if (!yakin) return;

        fetch('http://127.0.0.1:5000/api/delete-my-data', {
            method: 'DELETE',
            credentials: 'include'
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('Gagal menghapus data.');
            }
            return response.json();
        })
        .then(data => {
            alert(data.message);
            window.location.reload();
        })
        .catch(error => {
            alert(error.message);
        });
    });
})();
