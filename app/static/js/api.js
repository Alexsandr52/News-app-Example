/**
 * ========================================
 * API Client для News App
 * ========================================
 * Этот модуль предоставляет функции для взаимодействия с API
 * Все запросы автоматически включают JWT токен
 * ========================================
 */

const API = {
    baseURL: '/api',

    /**
     * Получить заголовки с токеном авторизации
     */
    getHeaders() {
        const token = localStorage.getItem('access_token');
        const headers = {
            'Content-Type': 'application/json'
        };
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        return headers;
    },

    /**
     * Выполнить запрос к API
     */
    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            ...options,
            headers: {
                ...this.getHeaders(),
                ...options.headers
            }
        };

        try {
            const response = await fetch(url, config);

            // Если токен просрочен (401), пытаемся обновить
            if (response.status === 401 && endpoint !== '/auth/refresh') {
                const refreshed = await this.refreshToken();
                if (refreshed) {
                    // Повторяем запрос с новым токеном
                    return this.request(endpoint, options);
                }
            }

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Произошла ошибка');
            }

            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    },

    /**
     * Обновить токен
     */
    async refreshToken() {
        const refreshToken = localStorage.getItem('refresh_token');
        if (!refreshToken) return false;

        try {
            const response = await fetch(`${this.baseURL}/auth/refresh`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ refresh_token: refreshToken })
            });

            if (response.ok) {
                const data = await response.json();
                localStorage.setItem('access_token', data.access_token);
                localStorage.setItem('refresh_token', data.refresh_token);
                return true;
            }
        } catch (error) {
            console.error('Token refresh error:', error);
        }

        // Если не удалось обновить, выходим
        this.logout();
        return false;
    },

    /**
     * Выход из системы
     */
    logout() {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user');
        window.location.href = '/login';
    },

    // ========================================
    // Auth API
    // ========================================

    auth: {
        async register(data) {
            return API.request('/auth/register', {
                method: 'POST',
                body: JSON.stringify(data)
            });
        },

        async login(username, password) {
            const data = await API.request('/auth/login', {
                method: 'POST',
                body: JSON.stringify({ username, password })
            });

            // Сохраняем токены и данные пользователя
            localStorage.setItem('access_token', data.access_token);
            localStorage.setItem('refresh_token', data.refresh_token);
            localStorage.setItem('user', JSON.stringify(data.user));

            return data;
        },

        async getCurrentUser() {
            return API.request('/auth/me');
        }
    },

    // ========================================
    // News API
    // ========================================

    news: {
        async getAll(params = {}) {
            const query = new URLSearchParams(params).toString();
            return API.request(`/news/?${query}`);
        },

        async getById(id) {
            return API.request(`/news/${id}`);
        },

        async create(data) {
            return API.request('/news/', {
                method: 'POST',
                body: JSON.stringify(data)
            });
        },

        async update(id, data) {
            return API.request(`/news/${id}`, {
                method: 'PUT',
                body: JSON.stringify(data)
            });
        },

        async delete(id) {
            return API.request(`/news/${id}`, {
                method: 'DELETE'
            });
        },

        async publish(id) {
            return API.request(`/news/${id}/publish`, {
                method: 'POST'
            });
        },

        async getCategories() {
            return API.request('/news/categories');
        }
    },

    // ========================================
    // Users API
    // ========================================

    users: {
        async getAll(params = {}) {
            const query = new URLSearchParams(params).toString();
            return API.request(`/users/?${query}`);
        },

        async getById(id) {
            return API.request(`/users/${id}`);
        },

        async update(id, data) {
            return API.request(`/users/${id}`, {
                method: 'PUT',
                body: JSON.stringify(data)
            });
        },

        async delete(id) {
            return API.request(`/users/${id}`, {
                method: 'DELETE'
            });
        },

        async addRole(userId, roleName) {
            return API.request(`/users/${userId}/roles`, {
                method: 'POST',
                body: JSON.stringify({ role: roleName })
            });
        },

        async removeRole(userId, roleName) {
            return API.request(`/users/${userId}/roles/${roleName}`, {
                method: 'DELETE'
            });
        }
    },

    // ========================================
    // Roles API
    // ========================================

    roles: {
        async getAll() {
            return API.request('/roles/');
        },

        async getById(id) {
            return API.request(`/roles/${id}`);
        },

        async create(data) {
            return API.request('/roles/', {
                method: 'POST',
                body: JSON.stringify(data)
            });
        },

        async addPermission(roleId, permissionData) {
            return API.request(`/roles/${roleId}/permissions`, {
                method: 'POST',
                body: JSON.stringify(permissionData)
            });
        },

        async removePermission(roleId, permissionId) {
            return API.request(`/roles/${roleId}/permissions/${permissionId}`, {
                method: 'DELETE'
            });
        },

        async getAllPermissions() {
            return API.request('/roles/permissions');
        }
    },

    // ========================================
    // Comments API
    // ========================================

    comments: {
        async getByNews(newsId) {
            return API.request(`/comments/news/${newsId}`);
        },

        async create(newsId, content) {
            return API.request(`/comments/news/${newsId}`, {
                method: 'POST',
                body: JSON.stringify({ content })
            });
        },

        async update(id, content) {
            return API.request(`/comments/${id}`, {
                method: 'PUT',
                body: JSON.stringify({ content })
            });
        },

        async delete(id) {
            return API.request(`/comments/${id}`, {
                method: 'DELETE'
            });
        }
    }
};

/**
 * Проверить авторизацию пользователя
 */
function isAuthenticated() {
    return !!localStorage.getItem('access_token');
}

/**
 * Получить данные текущего пользователя
 */
function getCurrentUser() {
    const userStr = localStorage.getItem('user');
    return userStr ? JSON.parse(userStr) : null;
}

/**
 * Проверить имеет ли пользователь роль
 */
function hasRole(roleName) {
    const user = getCurrentUser();
    return user && user.roles && user.roles.includes(roleName);
}

/**
 * Проверить имеет ли пользователь разрешение
 */
function hasPermission(resource, action) {
    // Упрощенная проверка (в реальном приложении нужно проверять через API)
    const user = getCurrentUser();
    return user && user.roles && user.roles.includes('admin');
}
