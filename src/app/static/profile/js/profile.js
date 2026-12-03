const leave_family_btn = document.getElementById('leave-for-family');
const leave_account_btn = document.getElementById('leave-for-account');

leave_family_btn?.addEventListener('click', async (e) => {
    e.preventDefault();
    if (!confirm('Вы действительно хотите выйти из семьи?')) return;
    try {
        const res = await fetch('/leave/family', {
            method: 'PATCH'
        });
        const result = await res.json();
        if (res.ok) {
            window.location.href = '/';
        } else {
            showError(`Ошибка ${result.detail}`);
            return;
        }
    } catch(error) {
        showError('Произошла ошибка сервера. Попробуйте позже');
        return;
    }
});

leave_account_btn?.addEventListener('click', async (e) => {
    e.preventDefault();
    if (!confirm('Действительно выйти из аккаунта?')) return;
    try {
        const res = await fetch("/api/logout", {
            method: 'POST'
        });
        const result = await res.json();
        
        if (res.ok || res.redirected) {
            window.location.href = "/";
        }
    } catch(error) {
        showError('Произошла ошибка сервера. Попробуйте позже');
    }
});