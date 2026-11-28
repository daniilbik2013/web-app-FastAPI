const errorModal = document.getElementById('errorModal');
const errorMessage = document.getElementById('errorMessage');
const errorCloseBtn = document.getElementById('errorCloseBtn');

const successModal = document.getElementById('successModal');
const successMessage = document.getElementById('successMessage');
const successCloseBtn = document.getElementById('successCloseBtn');
let successTimeout;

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
        if (e.target === errorModal) window.closeErrorModal();
    });
}

window.showSuccess = function(message) {
    if (successMessage && successModal) {
        successMessage.textContent = message;
        successModal.classList.add('active');

        clearTimeout(successTimeout);
        successTimeout = setTimeout(() => {
            window.closeSuccessModal();
        }, 2000);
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
        if (e.target === successModal) window.closeSuccessModal();
    });
}