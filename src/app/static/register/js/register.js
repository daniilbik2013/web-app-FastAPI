const sleep = (ms) => new Promise(resolve => setTimeout(resolve, ms));

function togglePassword(inputId, btn) {
    const input = document.getElementById(inputId);
    const eyeOpen = btn.querySelector('.eye-open');
    const eyeClosed = btn.querySelector('.eye-closed');

    if (input.type === 'password') {
        input.type = 'text';
        eyeOpen.style.display = 'none';
        eyeClosed.style.display = 'block';
    } else {
        input.type = 'password';
        eyeOpen.style.display = 'block';
        eyeClosed.style.display = 'none';
    }
}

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
        const username = document.getElementById('username').value.trim();
        const password = document.getElementById('password').value;
        const role = document.querySelector('input[name="role"]:checked').value;

        if (!agreeCheckbox.checked) {
            showError('Для регистрации нужно подтвердить пользовательское соглашение');
            return;
        }
        if (name.length < 2 || name.length > 40) {
            showError('Имя должно содержать от 2 до 40 символов');
            return;
        }
        if (username.length < 8 || username.length > 40) {
            showError('Логин должен содержать от 8 до 40 символов');
            return;
        }
        if (password.length < 8 || password.length > 40) {
            showError('Пароль должен содержать от 8 до 40 символов');
            return;
        }

        try {
            const response = await fetch('/api/register', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ name, username, password, role })
            });
            const result = await response.json();

            if (response.ok) {
                showSuccess('Успешная регистрация');
                await sleep(2000);
                window.location.href = '/app';
            } else {
                showError('Произошла ошибка при регистрации. Проверьте введенные данные.');
            }
        } catch (error) {
            showError('Не удалось связаться с сервером. Попробуйте позже.');
        }
    });
});