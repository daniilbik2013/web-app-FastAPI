document.addEventListener('DOMContentLoaded', () => {
    const openBtns = document.querySelectorAll('.open-modal-btn, .task-ready');
    const footerButtons = document.querySelectorAll('.footer-box');
    const deleteModal = document.querySelector('#deleteModal');
    const cancelDeleteBtn = document.querySelector('#cancel-delete-btn');
    const confirmDeleteBtn = document.querySelector('#confirm-delete-btn');
    const openDeleteBtns = document.querySelectorAll('.btn-delete-task');
    let task_to_delete = null;
    
    openDeleteBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            task_to_delete = btn.dataset.id;
            const editModal = btn.closest('.modal-overlay');
            if (editModal) editModal.classList.remove('active');
            if (deleteModal) deleteModal.classList.add('active');
        });
    });
    if (deleteModal) {
    deleteModal.addEventListener('click', (e) => {
        deleteModal.classList.remove('active');
    });
}
    cancelDeleteBtn.addEventListener('click', () => {
        if (deleteModal) {
            deleteModal.classList.remove('active');
        }
    });
    confirmDeleteBtn.addEventListener('click', async(e) => {
        e.preventDefault();
        
        if (!task_to_delete) {
            showError('Не удалось найти задание с таким Id');
            return;
        }
        try {
            const response = await fetch(`/api/delete/task/${task_to_delete}`, {
                method: 'DELETE',
                headers: {'Content-Type': 'application/json'}
            });
            const result = await response.json();
            
            if (response.ok) {
                showSuccess('Задание успешно удалено');
                if (deleteModal) {
                    deleteModal.classList.remove('active');
                }
              setTimeout(() => {
                location.reload();
              }, 1000);
            } else {
                showError(result.detail);
                return;
            }
        } catch(error) {
            showError('Упс.. Произошли проблемы на стороне сервера. Попробуйте позже');
            return;
        }
    });
    
    const taskButtons = document.querySelectorAll('.btn-completed-task');
    
    taskButtons.forEach(btn => {
        btn.addEventListener('click', async() => {
            const taskId = btn.getAttribute('data-task-id');
            const status = btn.getAttribute('data-action');
            
            const url = `/api/task/update/status/${taskId}`;
            
            try {
                const res = await fetch(url, {
                    method: 'PATCH',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({'status': status})
                });
                const reslt = await res.json();
                
                if (!res.ok) {
                    showError(`Произошла ошибка ${reslt.detail}`);
                    setTimeout(() => location.reload(), 2000);
                    return;
                } else {
                    location.reload();
                }
                
            } catch(error) {
                showError('Произошла ошибка с сервером. Попробуйте позже')
            }
        });
    
    const updateModal = document.querySelector('#update-modal');
    const openUpdateBtns = document.querySelectorAll('.btn-update-task');
    const confirmUpdateBtn = document.querySelector('#confirm-update-btn');
    let task_to_update = null;
    
    openUpdateBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            task_to_update = btn.dataset.id;
            const editModal = btn.closest('.modal-overlay');
            if (editModal) editModal.classList.remove('active');
            if (updateModal) updateModal.classList.add('active');
        });
    });
    
    if (updateModal) {
        updateModal.addEventListener('click', (e) => {
            if (e.target === updateModal) {
                updateModal.classList.remove('active');
            }
        });
    }
    
    confirmUpdateBtn.addEventListener('click', async(e) => {
        const name = document.querySelector('#title').value;
        const desc = document.querySelector('#description').value;
        const rew = document.querySelector('#reward').value;
        
        if (!name || name.length < 5 || name.length > 60) {
            showError('Имя не должно быть меньше 5 символов и не больше 60');
            return;
        } else if (!desc || desc.length < 10 || desc.length > 200) {
            showError('Описание не должно быть меньше 10 символов и не больше 200');
            return;
        } else if (!rew || rew < 1) {
            showError('Награда не должна быть меньше 1 рубля');
            return;
        } else if (rew > 100000) {
            showError('Награда не должна быть больше 100000 рублей');
            return;
        } else if (!task_to_update) {
            showError('Не удалось найти задание с таким id');
            return;
        }
        try {
            const response = await fetch(`/api/update/task/${task_to_update}`, {
                method: 'PATCH',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({'title': name, 'description': desc, reward: rew})
            });
            
            const result = await response.json();
            
            if (response.ok) {
                showSuccess('Успешное изменение задания');
                if (updateModal) {
                    updateModal.classList.remove('active');
                }
                setTimeout(() => {
                    location.reload();
                }, 1000);
            } else {
                showError(result.detail);
                return;
            }
        } catch(error) {
            showError('Упс.. Произошли проблемы на стороне сервера. Попробуйте позже');
            return;
        }
    });
    
    openBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetId = btn.dataset.target;
            const targetModal = document.getElementById(targetId);
            
            if (targetModal) {
                targetModal.classList.add('active');
            }
        });
    });

    document.addEventListener('click', (e) => {
        if (e.target.closest('.modal-close') || e.target.closest('.close-modal-btn')) {
            const modal = e.target.closest('.modal-overlay');
            if (modal) modal.classList.remove('active');
        }
        
        if (e.target.classList.contains('modal-overlay')) {
            e.target.classList.remove('active');
        }
    });

    document.addEventListener('change', (e) => {
        if (e.target.classList.contains('input-file-hidden')) {
            const wrapper = e.target.closest('.input-file-wrapper');
            const display = wrapper.querySelector('.file-name');
            
            if (e.target.files && e.target.files.length > 0) {
                display.textContent = e.target.files[0].name;
                display.style.color = 'var(--text-main)';
            } else {
                display.textContent = 'Прикрепить фото';
                display.style.color = 'var(--text-muted)';
            }
        }
    });
});
});