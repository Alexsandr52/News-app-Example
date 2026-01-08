/**
 * ========================================
 * Панель администратора
 * ========================================
 */

// Загрузка таблицы пользователей
async function loadUsersTable() {
    const container = document.getElementById('users-table');

    try {
        const data = await API.users.getAll({ per_page: 50 });

        if (data.users && data.users.length > 0) {
            container.innerHTML = `
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Пользователь</th>
                            <th>Email</th>
                            <th>Роли</th>
                            <th>Статус</th>
                            <th>Действия</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${data.users.map(user => createUserRow(user)).join('')}
                    </tbody>
                </table>
            `;
        } else {
            container.innerHTML = '<p class="no-data">Пользователей не найдено</p>';
        }
    } catch (error) {
        console.error('Error loading users:', error);
        container.innerHTML = '<p class="error">Ошибка загрузки</p>';
    }
}

// Создать строку пользователя
function createUserRow(user) {
    const roles = user.roles || [];
    const rolesBadges = roles.map(role =>
        `<span class="badge badge-${role}">${role}</span>`
    ).join(' ');

    const statusBadge = user.is_active ?
        '<span class="badge badge-success">Активен</span>' :
        '<span class="badge badge-danger">Заблокирован</span>';

    return `
        <tr>
            <td>${user.id}</td>
            <td>
                <strong>${user.full_name || user.username}</strong>
                <br><small>@${user.short_username}</small>
            </td>
            <td>${user.email}</td>
            <td>${rolesBadges || '-'}</td>
            <td>${statusBadge}</td>
            <td>
                <button onclick="manageUserRoles(${user.id}, '${user.short_username}', ${JSON.stringify(roles).replace(/"/g, '&quot;')})"
                        class="btn-icon" title="Управление ролями">
                    <i class="fas fa-user-tag"></i>
                </button>
                ${user.is_active ?
                    `<button onclick="toggleUserStatus(${user.id})" class="btn-icon btn-warning" title="Блокировать">
                        <i class="fas fa-ban"></i>
                    </button>` :
                    `<button onclick="toggleUserStatus(${user.id})" class="btn-icon btn-success" title="Разблокировать">
                        <i class="fas fa-check"></i>
                    </button>`
                }
            </td>
        </tr>
    `;
}

// Управление ролями пользователя
let currentUserId = null;
let currentUserRoles = [];

function manageUserRoles(userId, username, roles) {
    currentUserId = userId;
    currentUserRoles = roles || [];

    document.getElementById('user-roles-name').textContent = username;

    // Отображаем текущие роли
    const rolesList = document.getElementById('user-roles-list');
    if (currentUserRoles.length > 0) {
        rolesList.innerHTML = currentUserRoles.map(role =>
            `<span class="badge badge-${role}">
                ${role}
                <i class="fas fa-times" onclick="removeUserRole('${role}')"></i>
            </span>`
        ).join(' ');
    } else {
        rolesList.innerHTML = '<p>Нет ролей</p>';
    }

    showModal('user-roles-modal');
}

// Добавить роль пользователю
async function addRoleToUser() {
    const select = document.getElementById('add-role-select');
    const role = select.value;

    if (!role) {
        showNotification('Выберите роль', 'error');
        return;
    }

    try {
        await API.users.addRole(currentUserId, role);
        showNotification('Роль добавлена', 'success');
        loadUsersTable();
        closeModal('user-roles-modal');
    } catch (error) {
        handleApiError(error);
    }
}

// Удалить роль у пользователя
async function removeUserRole(roleName) {
    if (!confirmAction(`Удалить роль ${roleName}?`)) return;

    try {
        await API.users.removeRole(currentUserId, roleName);
        showNotification('Роль удалена', 'success');
        loadUsersTable();
        closeModal('user-roles-modal');
    } catch (error) {
        handleApiError(error);
    }
}

// Блокировать/разблокировать пользователя
async function toggleUserStatus(userId) {
    // В реальном приложении здесь должен быть API endpoint
    showNotification('Функция в разработке', 'info');
}

// Поиск пользователей
function searchUsers() {
    const search = document.getElementById('user-search').value;
    // Реализовать поиск
    console.log('Search:', search);
}

// Загрузка таблицы ролей
async function loadRolesTable() {
    const container = document.getElementById('roles-table');

    try {
        const data = await API.roles.getAll();

        if (data.roles && data.roles.length > 0) {
            container.innerHTML = `
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>Роль</th>
                            <th>Описание</th>
                            <th>Разрешения</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${data.roles.map(role => createRoleRow(role)).join('')}
                    </tbody>
                </table>
            `;
        } else {
            container.innerHTML = '<p class="no-data">Ролей не найдено</p>';
        }
    } catch (error) {
        console.error('Error loading roles:', error);
        container.innerHTML = '<p class="error">Ошибка загрузки</p>';
    }
}

// Создать строку роли
function createRoleRow(role) {
    const permissions = role.permissions || [];
    const permissionsList = permissions.length > 0 ?
        permissions.slice(0, 5).map(p => `<code>${p}</code>`).join(' ') +
        (permissions.length > 5 ? ` и еще ${permissions.length - 5}` : '') :
        '-';

    return `
        <tr>
            <td><strong>${role.name}</strong></td>
            <td>${role.description || '-'}</td>
            <td>${permissionsList}</td>
            <td>
                <button onclick="manageRolePermissions(${role.id}, '${role.name}')"
                        class="btn-icon" title="Управление разрешениями">
                    <i class="fas fa-key"></i>
                </button>
            </td>
        </tr>
    `;
}

// Загрузка таблицы аудита
async function loadAuditTable() {
    const container = document.getElementById('audit-table');
    container.innerHTML = '<p class="info">Логи аудита в разработке</p>';
}

// Создать роль
async function showCreateRoleModal() {
    // Загружаем список ролей для select
    try {
        const data = await API.roles.getAll();
        const roles = data.roles || [];

        // Заполняем select для управления ролями пользователя
        const select = document.getElementById('add-role-select');
        select.innerHTML = '<option value="">Выберите роль</option>' +
            roles.map(r => `<option value="${r.name}">${r.name}</option>`).join('');
    } catch (error) {
        console.error('Error loading roles:', error);
    }

    showModal('create-role-modal');
}

// Создать новую роль
async function createRole() {
    const name = document.getElementById('role-name').value.trim();
    const description = document.getElementById('role-description').value.trim();

    if (!name) {
        showNotification('Введите название роли', 'error');
        return;
    }

    try {
        await API.roles.create({ name, description });
        showNotification('Роль создана', 'success');
        closeModal('create-role-modal');
        loadRolesTable();

        // Очищаем форму
        document.getElementById('role-name').value = '';
        document.getElementById('role-description').value = '';
    } catch (error) {
        handleApiError(error);
    }
}

// Управление разрешениями роли
let currentRoleId = null;
let currentRoleName = null;
let currentRolePermissions = [];

async function manageRolePermissions(roleId, roleName) {
    currentRoleId = roleId;
    currentRoleName = roleName;

    document.getElementById('role-permissions-name').textContent = roleName;

    try {
        // Получаем данные роли с разрешениями
        const data = await API.roles.getById(roleId);
        const role = data.role;

        currentRolePermissions = role.permissions || [];

        // Отображаем текущие разрешения
        const permissionsList = document.getElementById('role-permissions-list');
        if (currentRolePermissions.length > 0) {
            permissionsList.innerHTML = currentRolePermissions.map(p => {
                // Разбираем формат "resource:action"
                const parts = p.split(':');
                const resource = parts[0];
                const action = parts[1];

                return `
                    <div class="permission-item">
                        <span class="permission-badge">
                            <strong>${resource}</strong>: ${action}
                        </span>
                        <button onclick="removePermissionFromRole(${roleId}, '${p}')"
                                class="btn-icon btn-danger"
                                title="Удалить разрешение">
                            <i class="fas fa-times"></i>
                        </button>
                    </div>
                `;
            }).join('');
        } else {
            permissionsList.innerHTML = '<p>Нет разрешений</p>';
        }

        showModal('role-permissions-modal');
    } catch (error) {
        handleApiError(error);
    }
}

// Добавить разрешение роли
async function addPermissionToRole() {
    const resource = document.getElementById('permission-resource').value.trim();
    const action = document.getElementById('permission-action').value.trim();
    const description = document.getElementById('permission-description').value.trim();

    if (!resource || !action) {
        showNotification('Заполните resource и action', 'error');
        return;
    }

    try {
        await API.roles.addPermission(currentRoleId, { resource, action, description });
        showNotification('Разрешение добавлено', 'success');
        closeModal('add-permission-modal');

        // Перезагружаем список разрешений
        await manageRolePermissions(currentRoleId, currentRoleName);
    } catch (error) {
        handleApiError(error);
    }
}

// Удалить разрешение у роли
async function removePermissionFromRole(roleId, permissionName) {
    if (!confirmAction(`Удалить разрешение ${permissionName}?`)) return;

    try {
        // Сначала получаем ID разрешения из API всех разрешений
        const data = await API.roles.getAllPermissions();
        const permissions = data.permissions || [];

        const permission = permissions.find(p => `${p.resource}:${p.action}` === permissionName);

        if (!permission) {
            showNotification('Разрешение не найдено', 'error');
            return;
        }

        await API.roles.removePermission(roleId, permission.id);
        showNotification('Разрешение удалено', 'success');

        // Перезагружаем список разрешений
        await manageRolePermissions(roleId, currentRoleName);
    } catch (error) {
        handleApiError(error);
    }
}

// Показать модальное окно добавления разрешения
function showAddPermissionModal() {
    document.getElementById('permission-resource').value = '';
    document.getElementById('permission-action').value = '';
    document.getElementById('permission-description').value = '';

    showModal('add-permission-modal');
}

// Инициализация
document.addEventListener('DOMContentLoaded', function() {
    // Загружаем первую вкладку
    loadUsersTable();
});
