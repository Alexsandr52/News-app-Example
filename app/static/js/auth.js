/**
 * ========================================
 * Аутентификация (вход и регистрация)
 * ========================================
 */

// Вход в систему
async function login(event) {
    event.preventDefault();

    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const errorDiv = document.getElementById('login-error');

    try {
        // Показываем индикатор загрузки
        const submitBtn = event.target.querySelector('button[type="submit"]');
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Вход...';

        const data = await API.auth.login(username, password);

        showNotification('Успешный вход!', 'success');

        // Перенаправляем на главную страницу
        setTimeout(() => {
            window.location.href = '/';
        }, 1000);

    } catch (error) {
        errorDiv.textContent = error.message;
        errorDiv.style.display = 'block';

        // Восстанавливаем кнопку
        const submitBtn = event.target.querySelector('button[type="submit"]');
        submitBtn.disabled = false;
        submitBtn.innerHTML = '<i class="fas fa-sign-in-alt"></i> Войти';
    }
}

// Регистрация
async function register(event) {
    event.preventDefault();

    const errorDiv = document.getElementById('register-error');
    const successDiv = document.getElementById('register-success');

    // Собираем данные формы
    const data = {
        short_username: document.getElementById('short-username').value,
        username: document.getElementById('username').value,
        secondname: document.getElementById('secondname').value,
        email: document.getElementById('email').value,
        password: document.getElementById('password').value
    };

    const passwordConfirm = document.getElementById('password-confirm').value;

    // Очистка предыдущих сообщений
    errorDiv.style.display = 'none';
    successDiv.style.display = 'none';

    // Валидация
    if (data.password !== passwordConfirm) {
        errorDiv.textContent = 'Пароли не совпадают';
        errorDiv.style.display = 'block';
        return;
    }

    if (data.password.length < 6) {
        errorDiv.textContent = 'Пароль должен содержать минимум 6 символов';
        errorDiv.style.display = 'block';
        return;
    }

    // Валидация логина (только латинские буквы, цифры и подчеркивание)
    if (!/^[a-zA-Z0-9_]+$/.test(data.short_username)) {
        errorDiv.textContent = 'Логин может содержать только латинские буквы, цифры и знак подчеркивания';
        errorDiv.style.display = 'block';
        return;
    }

    try {
        // Показываем индикатор загрузки
        const submitBtn = event.target.querySelector('button[type="submit"]');
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Регистрация...';

        await API.auth.register(data);

        successDiv.textContent = 'Регистрация успешна! Теперь вы можете войти в систему.';
        successDiv.style.display = 'block';

        // Очищаем форму
        event.target.reset();

        // Перенаправляем на страницу входа через 2 секунды
        setTimeout(() => {
            window.location.href = '/login';
        }, 2000);

    } catch (error) {
        errorDiv.textContent = error.message;
        errorDiv.style.display = 'block';

        // Восстанавливаем кнопку
        const submitBtn = event.target.querySelector('button[type="submit"]');
        submitBtn.disabled = false;
        submitBtn.innerHTML = '<i class="fas fa-user-plus"></i> Зарегистрироваться';
    }
}
