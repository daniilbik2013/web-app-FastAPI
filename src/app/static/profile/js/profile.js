const modal = document.getElementById('modal');
const delete_account = document.getElementById('delete-account');
const close_modal = document.getElementById('modal-close');

function modal_active() {
    if (modal) {
        modal.classList.add('active');
    }
}

function modal_remove() {
    if (modal) {
        modal.classList.remove('active');
    }
}

const modal_name = document.getElementById('modal-name');

if (delete_account) {
    delete_account.addEventListener('click', () => {
        modal_active();
        modal_name.textContent = 'Удаление аккаунта. Данное действие нельзя будет отменить';
    });
}

if (modal) {
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal_remove();
        }
    });
}

const confirmBtn = document.getElementById('confirm-delete');

confirmBtn.addEventListener('click', async(e) => {
    e.preventDefault();
    try {
        const response = await fetch('/delete/account', {method: 'delete'});
        const result = await response.json();
        
        if (response.ok) {
            showSuccess('Успешное удаление аккаунта');
            setTimeout(() => location.reload(), 800);
            return;
        } else {
            showError(result.detail);
            return;
        }
        
        
    } catch(error) {
        showError('Проблемы с сервером. Попробуйте позже');
        return;
    }
});