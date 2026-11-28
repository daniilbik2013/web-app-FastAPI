const submitBtn = document.getElementById('submit-btn');

submitBtn.addEventListener('click', async(e) => {
    e.preventDefault();
    const name = document.getElementById('title').value.trim();
    const desc = document.getElementById('description').value.trim();
    const rew = document.getElementById('reward').value.trim();
    
    if (!name || name.length < 5 || name.length > 60) {
        showError('Имя не должно быть меньше 5 символов и не больше 60');
        return;
    }
    if (!desc || desc.length < 10 || desc.length > 200) {
        showError('Описание не должно быть меньше 10 символов и не больше 200');
        return;
    }
    if (!rew || rew < 1) {
        showError('Награда не должна быть меньше 1 рубля');
        return;
    } else if (rew > 999999) {
        showError('Награда не должна быть больше 999999 рублей');
        return;
    }
    
    try {
        const response = await fetch('/api/add/task', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                'title': name,
                'description': desc,
                'reward': rew
            })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showSuccess('Задача успешно создалась');
            window.location.href = '/ui/parent';
        } else {
            showError('Произошла ошибка при создании задачи: ' || result.detail);
            return;
        }
    } catch(error) {
        showError('Произошла ошибка сервера');
        return;
    }
});