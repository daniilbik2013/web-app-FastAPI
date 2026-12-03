const sleep = (ms) => new Promise(resolve => setTimeout(resolve, ms));

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('registerForm');
    const agreeCheckbox = document.getElementById('agree');
    const submitBtn = document.getElementById('submitBtn');

    agreeCheckbox.addEventListener('change', function() {
        submitBtn.disabled = !this.checked;
    });

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const name = document.getElementById('name').value.trim();

        if (!agreeCheckbox.checked) {
            showError('Для регистрации нужно подтвердить пользовательское соглашение');
            return;
        }
        if (name.length < 2 || name.length > 40) {
            showError('Название семьи должно содержать от 2 до 40 символов');
            return;
        }

        try {
            const response = await fetch('/api/add/family', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ name })
            });
            const result = await response.json();

            if (response.ok) {
                showSuccess('Успешная создание семьи');
                await sleep(2000);
                window.location.href = '/ui/parent';
            } else {
                showError('Произошла ошибка при создании семьи. Проверьте введенные данные.');
            }
        } catch (error) {
            showError('Не удалось связаться с сервером. Попробуйте позже.');
        }
    });
});