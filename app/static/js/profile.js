// Загрузка профиля при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    loadProfile();
    checkAuth();
});

// Загрузка данных профиля
async function loadProfile() {
    try {
        const response = await fetch('/api/profile', {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('access_token')}`
            }
        });

        if (!response.ok) {
            throw new Error('Ошибка загрузки профиля');
        }

        const data = await response.json();
        const user = data.user;

        // Заполняем данные в форме
        document.getElementById('short_username').value = user.short_username;
        document.getElementById('username').value = user.username;
        document.getElementById('secondname').value = user.secondname;
        document.getElementById('email').value = user.email;

        // Обновляем заголовок
        document.getElementById('profile-fullname').textContent = user.full_name;

        // Отображаем роли
        const roles = user.roles || [];
        document.getElementById('profile-roles').textContent = roles.length > 0
            ? roles.map(r => r.toUpperCase()).join(', ')
            : 'ЧИТАТЕЛЬ';

        // Отображаем дату регистрации
        if (user.created_at) {
            const createdDate = new Date(user.created_at);
            document.getElementById('stat-created').textContent = createdDate.toLocaleDateString('ru-RU');
        }

        // Загружаем статистику (если есть)
        loadStatistics();
    } catch (error) {
        console.error('Ошибка:', error);
        showError('profile-error', 'Ошибка загрузки профиля');
    }
}

// Загрузка статистики пользователя
async function loadStatistics() {
    try {
        // Получаем количество новостей пользователя
        const newsResponse = await fetch('/api/news?author=current', {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('access_token')}`
            }
        });

        if (newsResponse.ok) {
            const newsData = await newsResponse.json();
            document.getElementById('stat-news').textContent = newsData.total || 0;
        }

        // Комментарии можно получить аналогично, если API поддерживает
        document.getElementById('stat-comments').textContent = '0';
    } catch (error) {
        console.error('Ошибка загрузки статистики:', error);
    }
}

// Обновление профиля
async function updateProfile(event) {
    event.preventDefault();

    hideMessage('profile-error');
    hideMessage('profile-success');

    const username = document.getElementById('username').value.trim();
    const secondname = document.getElementById('secondname').value.trim();
    const email = document.getElementById('email').value.trim();

    if (!username || !secondname || !email) {
        showError('profile-error', 'Все поля обязательны для заполнения');
        return;
    }

    try {
        const response = await fetch('/api/profile', {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('access_token')}`
            },
            body: JSON.stringify({
                username,
                secondname,
                email
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Ошибка обновления профиля');
        }

        showSuccess('profile-success', 'Профиль успешно обновлен');
        loadProfile();
        updateNavigation();
    } catch (error) {
        console.error('Ошибка:', error);
        showError('profile-error', error.message);
    }
}

// Изменение пароля
async function changePassword(event) {
    event.preventDefault();

    hideMessage('password-error');
    hideMessage('password-success');

    const currentPassword = document.getElementById('current_password').value;
    const newPassword = document.getElementById('new_password').value;
    const confirmPassword = document.getElementById('confirm_password').value;

    if (!currentPassword || !newPassword || !confirmPassword) {
        showError('password-error', 'Все поля обязательны для заполнения');
        return;
    }

    if (newPassword.length < 6) {
        showError('password-error', 'Новый пароль должен быть не менее 6 символов');
        return;
    }

    if (newPassword !== confirmPassword) {
        showError('password-error', 'Пароли не совпадают');
        return;
    }

    try {
        const response = await fetch('/api/profile/password', {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('access_token')}`
            },
            body: JSON.stringify({
                current_password: currentPassword,
                new_password: newPassword
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Ошибка изменения пароля');
        }

        showSuccess('password-success', 'Пароль успешно изменен');

        // Очищаем форму
        document.getElementById('password-form').reset();
    } catch (error) {
        console.error('Ошибка:', error);
        showError('password-error', error.message);
    }
}

// Показать ошибку
function showError(elementId, message) {
    const element = document.getElementById(elementId);
    element.textContent = message;
    element.style.display = 'block';
}

// Показать успех
function showSuccess(elementId, message) {
    const element = document.getElementById(elementId);
    element.textContent = message;
    element.style.display = 'block';

    // Автоматически скрываем через 3 секунды
    setTimeout(() => {
        element.style.display = 'none';
    }, 3000);
}

// Скрыть сообщение
function hideMessage(elementId) {
    const element = document.getElementById(elementId);
    element.style.display = 'none';
}

// Проверка авторизации
function checkAuth() {
    const token = localStorage.getItem('access_token');
    if (!token) {
        window.location.href = '/login';
    }
}
