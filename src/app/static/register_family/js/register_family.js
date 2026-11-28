const sleep = (ms) => new Promise(resolve => setTimeout(resolve, ms));

const successModal = document.getElementById('successModal');
const successMessage = document.getElementById('successMessage');
const successCloseBtn = document.getElementById('successCloseBtn');

window.showSuccess = function(message) {
    if (successMessage && successModal) {
        successMessage.textContent = message;
        successModal.classList.add('active');
    }
};

window.closeSuccessModal = function() {
    if (successModal) {
        successModal.classList.remove('active');
        clearTimeout(successTimeout);
    }
};

if (successCloseBtn) {
    successCloseBtn.addEventListener('click', window.closeSuccessModal);
}

if (successModal) {
    successModal.addEventListener('click', function(e) {
        if (e.target === successModal) {
            window.closeSuccessModal();
        }
    });
}

const errorModal = document.getElementById('errorModal');
const errorMessage = document.getElementById('errorMessage');
const errorCloseBtn = document.getElementById('errorCloseBtn');

window.showError = function(message) {
    if (errorMessage && errorModal) {
        errorMessage.textContent = message;
        errorModal.classList.add('active');
    }
};

window.closeErrorModal = function() {
    if (errorModal) {
        errorModal.classList.remove('active');
    }
};

if (errorCloseBtn) {
    errorCloseBtn.addEventListener('click', window.closeErrorModal);
}

if (errorModal) {
    errorModal.addEventListener('click', function(e) {
        if (e.target === errorModal) {
            window.closeErrorModal();
        }
    });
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