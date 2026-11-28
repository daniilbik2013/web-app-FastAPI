const submit = document.getElementById('submitBtn');
const subm_fam = document.getElementById('subm-btn');
const family_box = document.querySelector('.family-box');

submit.addEventListener('click', async(e) => {
    e.preventDefault();
    
    const code = document.getElementById('code').value.trim();
    
    if (!code || code.length < 12 || invite_code.length > 20) {
        showError('Поле для ввода не должно содержать менее 12 символов, более 20 символов или быть пустым');
        return;
    }
    try {
        const res = await fetch('/api/get/family', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({'invite_code': code})
        });
        const reslt = await res.json();
        if (!res.ok) {
            showError(`Ошибка ${reslt.detail}`)
            return;
        }
        
        const nameFam = document.querySelector('.name-family');
        const codeFam = document.querySelectorAll('.bio');
        
        if (nameFam) nameFam.textContent = reslt.family_data.name;
        if (codeFam[0]) codeFam[0].textContent = `Создатель: ${reslt.creator_name.name}`;
        if (codeFam[1]) codeFam[1].textContent = `Код приглашения: ${reslt.family_data.invite_code}`;
        
        if (family_box) family_box.classList.add('active');
    } catch(error) {
        showError('Ошибка сервера. Попробуйте позже');
        return;
    }
});

subm_fam.addEventListener('click', async(e) => {
    e.preventDefault();
    
    const inv_code = document.getElementById('code').value.trim();
    if (!inv_code || inv_code.length < 12 || inv_code.length > 20) {
        showError('Поле для ввода не должно содержать менее 12 символов, не более 20 символов или быть пустым');
        return;
    }
    try {
        const res = await fetch('/api/family/join', {
            method: 'PATCH',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({'invite_code': inv_code})
        });
        
        const reslt = await res.json();
        if (res.ok) {
            showSuccess('Поздравляем с вступлением в семью!');
            window.location = '/app';
            location.reload();
            return;
        } else {
            showError(`Произошла ошибка ${reslt.detail}`)
            return;
        }
    } catch(error) {
        showError('Произошла ошибка на сервере. Попробуйте позже');
        return;
    }
});