document.addEventListener("DOMContentLoaded", () => {
    
    const openButtons = document.querySelectorAll('.open-modal-btn');
    openButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const id = btn.getAttribute('data-modal-id');
            const modal = document.getElementById('modal-' + id);
            if (modal) modal.classList.add('active');
        });
    });
    
    const modals = document.querySelectorAll('.modal-overlay');
    
    const close = (modal) => {
        modal.classList.remove('active');
    }
    
    modals.forEach(modal => {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) close(modal);
        });
        const closeBtn = modal.querySelector('.modal-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', () => {
                close(modal);
            });
        }
    });
    
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            const modalActive = document.querySelector('.modal-overlay.active');
            if (modalActive) close(modalActive);
        }
    });
    
    
    const taskButtons = document.querySelectorAll('.btn-update-status, .btn-delete-task, .btn-update-task');
    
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
    });
});