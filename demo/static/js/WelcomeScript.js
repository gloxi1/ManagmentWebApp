document.addEventListener('DOMContentLoaded', function() {
    const btn = document.getElementById('continueBtn');
    if (btn) {
        btn.addEventListener('click', function() {
            // Теперь используем реальные данные из Django
            if (window.userData.isAuthenticated) {
                // Пользователь вошёл – определяем роль по группам
                if (window.userData.groups.includes('Managers')) {
                    window.location.href = '/adm/';
                } else {
                    window.location.href = '/home/';
                }
            } else {
                // Не вошёл – отправляем на страницу входа или регистрации
                window.location.href = '/accounts/login/';
            }
        });
    }
});