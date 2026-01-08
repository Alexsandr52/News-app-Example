/**
 * ========================================
 * Главный JavaScript файл News App
 * ========================================
 * Глобальные функции и инициализация приложения
 * ========================================
 */

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    checkAuth();
    initMobileMenu();
});

/**
 * Проверить авторизацию и обновить UI
 */
function checkAuth() {
    const authenticated = isAuthenticated();
    const user = getCurrentUser();

    const authLinks = document.getElementById('auth-links');
    const guestLinks = document.getElementById('guest-links');
    const usernameDisplay = document.getElementById('username-display');
    const adminLink = document.querySelector('.admin-link');

    if (authenticated && user) {
        // Показать ссылки для авторизованных
        if (authLinks) authLinks.style.display = 'flex';
        if (guestLinks) guestLinks.style.display = 'none';
        if (usernameDisplay) usernameDisplay.textContent = user.short_username || user.username;

        // Показать ссылку на админку для админов
        if (adminLink && user.roles && user.roles.includes('admin')) {
            adminLink.style.display = 'inline-block';
        }

        // Показать кнопку создания новости для редакторов
        if (user.roles && (user.roles.includes('editor') ||
            user.roles.includes('journalist') ||
            user.roles.includes('admin'))) {
            const createBtn = document.getElementById('create-news-btn');
            if (createBtn) createBtn.style.display = 'block';
        }
    } else {
        // Показать ссылки для гостей
        if (authLinks) authLinks.style.display = 'none';
        if (guestLinks) guestLinks.style.display = 'flex';
    }
}

/**
 * Мобильное меню
 */
function initMobileMenu() {
    // Дополнительная инициализация если нужна
}

function toggleMobileMenu() {
    const navMenu = document.querySelector('.nav-menu');
    navMenu.classList.toggle('active');
}

/**
 * Выход из системы
 */
async function logout() {
    try {
        await API.request('/auth/logout', { method: 'POST' });
    } catch (error) {
        console.error('Logout error:', error);
    } finally {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user');
        window.location.href = '/';
    }
}

/**
 * Показать уведомление
 */
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
        <span>${message}</span>
        <button onclick="this.parentElement.remove()"><i class="fas fa-times"></i></button>
    `;

    document.body.appendChild(notification);

    // Автоматически скрыть через 5 секунд
    setTimeout(() => {
        notification.remove();
    }, 5000);
}

/**
 * Показать/скрыть модальное окно
 */
function showModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.display = 'flex';
        document.body.style.overflow = 'hidden';
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.display = 'none';
        document.body.style.overflow = 'auto';
    }
}

// Закрытие модального окна при клике вне его
window.onclick = function(event) {
    if (event.target.classList.contains('modal')) {
        event.target.style.display = 'none';
        document.body.style.overflow = 'auto';
    }
}

/**
 * Форматировать дату
 */
function formatDate(dateString) {
    if (!dateString) return 'Не указано';

    const date = new Date(dateString);
    const now = new Date();
    const diff = now - date;

    // Если сегодня
    if (diff < 86400000 && date.getDate() === now.getDate()) {
        return 'Сегодня в ' + date.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' });
    }

    // Если вчера
    const yesterday = new Date(now);
    yesterday.setDate(yesterday.getDate() - 1);
    if (date.getDate() === yesterday.getDate() && date.getMonth() === yesterday.getMonth()) {
        return 'Вчера в ' + date.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' });
    }

    // Иначе полная дата
    return date.toLocaleDateString('ru-RU', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

/**
 * Форматировать относительную дату (например, "2 часа назад")
 */
function formatRelativeTime(dateString) {
    if (!dateString) return 'Не указано';

    const date = new Date(dateString);
    const now = new Date();
    const diff = Math.floor((now - date) / 1000); // разница в секундах

    if (diff < 60) return 'только что';
    if (diff < 3600) return `${Math.floor(diff / 60)} мин. назад`;
    if (diff < 86400) return `${Math.floor(diff / 3600)} ч. назад`;
    if (diff < 2592000) return `${Math.floor(diff / 86400)} дн. назад`;

    return formatDate(dateString);
}

/**
 * Обработать ошибки API
 */
function handleApiError(error) {
    console.error('API Error:', error);
    const message = error.message || 'Произошла ошибка. Попробуйте позже.';
    showNotification(message, 'error');

    // Если ошибка авторизации, перенаправляем на логин
    if (message.includes('токен') || message.includes('авториз')) {
        setTimeout(() => {
            window.location.href = '/login';
        }, 2000);
    }
}

/**
 * Переключение вкладок
 */
function showTab(tabName) {
    // Скрыть все вкладки
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });

    // Убрать активный класс со всех кнопок
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });

    // Показать нужную вкладку
    const targetTab = document.getElementById(`tab-${tabName}`);
    if (targetTab) {
        targetTab.classList.add('active');
    }

    // Активировать кнопку
    event.target.closest('.tab-btn').classList.add('active');

    // Загрузить данные для вкладки
    if (tabName === 'users') loadUsersTable();
    if (tabName === 'roles') loadRolesTable();
    if (tabName === 'audit') loadAuditTable();
}

/**
 * Подтверждение действия
 */
function confirmAction(message) {
    return confirm(message || 'Вы уверены?');
}

/**
 * Скопировать в буфер обмена
 */
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showNotification('Скопировано!', 'success');
    }).catch(err => {
        console.error('Copy error:', err);
    });
}

// Глобальный обработчик ошибок
window.addEventListener('unhandledrejection', function(event) {
    console.error('Unhandled promise rejection:', event.reason);
    handleApiError(event.reason);
});
