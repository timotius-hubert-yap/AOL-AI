
(function () {
    const notif = document.getElementById('notif-otomatis');
    const screenshot = document.getElementById('simpan-screenshot');
    const keluarga = document.getElementById('mode-keluarga');
    const ai = document.getElementById('bantu-ai');

    const checkboxes = {
        notif_otomatis: notif,
        simpan_screenshot: screenshot,
        mode_keluarga: keluarga,
        bantu_ai: ai
    };

    // Ambil pengaturan dari database
    fetch('http://127.0.0.1:5000/api/settings', {
        credentials: 'include'
    })
    .then(response => {
        if (!response.ok) throw new Error('Gagal mengambil pengaturan.');
        return response.json();
    })
    .then(data => {
        const settings = data.settings;

        Object.keys(checkboxes).forEach(key => {
            checkboxes[key].checked = Boolean(settings[key]);
        });
    })
    .catch(error => {
        console.error(error);
    });

    // Simpan setiap perubahan checkbox
    Object.keys(checkboxes).forEach(key => {
        checkboxes[key].addEventListener('change', function () {
            const settings = {};

            Object.keys(checkboxes).forEach(name => {
                settings[name] = checkboxes[name].checked ? 1 : 0;
            });

            fetch('http://127.0.0.1:5000/api/settings', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                credentials: 'include',
                body: JSON.stringify(settings)
            })
            .then(response => {
                if (!response.ok) throw new Error('Gagal menyimpan pengaturan.');
                return response.json();
            })
            .then(data => console.log(data.message))
            .catch(error => console.error(error));
        });
    });
})();
