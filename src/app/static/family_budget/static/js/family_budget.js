const topup_btn = document.getElementById('topup-btn');
const reset_btn = document.getElementById('reset-btn');
const modal = document.getElementById('update-modal');
const confirmBtn = document.getElementById('confirm');
const closeBtn = document.getElementById('modal-close');

if (topup_btn) {
topup_btn.addEventListener('click', () => {
    if (modal) modal.classList.add('active');
});
}

if (modal) {
modal.addEventListener('click', (e) => {
    if (e.target === modal) modal.classList.remove('active');
});
}
if (closeBtn) {
closeBtn.addEventListener('click', () => {
    if (modal) modal.classList.remove('active');
});
}

if (confirmBtn) {
confirmBtn.addEventListener('click', async(e) => {
    e.preventDefault();
    
    const budg = Number(document.getElementById('new-budget').value);
    if (!budg || budg < 1) {
         showError('Пополенние бюджета не может быть меньше 1 рубля');
         return;
    }
    try {
        const response = await fetch('/update/budget', {
            method: 'PATCH',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({'budget': budg})
        });
        const result = await response.json();
        if (response.ok) {
            showSuccess('Успешное пополнение бюджета');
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
}

if (reset_btn) {
reset_btn.addEventListener('click', async(e) => {
    e.preventDefault();
    if (!confirm('Действительно обнулить бюджет семьи? После подтверждения удалятся все задачи семьи. Действие нельзя будет отменить')) return;
    try {
        const response = await fetch('/reset/budget', {
            method: 'PATCH'
        });
        const result = await response.json();
        if (response.ok) {
           showSuccess('Успешное обнуление бюджета');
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
}