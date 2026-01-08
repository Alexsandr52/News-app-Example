/**
 * ========================================
 * Страница новостей
 * ========================================
 */

let currentPage = 1;
let currentFilters = {};

// Загрузка новостей
async function loadNews(page = 1) {
    const container = document.getElementById('news-container');
    const pagination = document.getElementById('pagination');

    // Показываем загрузку
    container.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i> Загрузка...</div>';

    try {
        // Собираем параметры фильтрации
        const params = {
            page: page,
            per_page: 10,
            ...currentFilters
        };

        const data = await API.news.getAll(params);

        if (data.news && data.news.length > 0) {
            container.innerHTML = data.news.map(news => createNewsCard(news)).join('');
            renderPagination(data.pages, data.page);
        } else {
            container.innerHTML = '<div class="no-data"><i class="fas fa-inbox"></i><p>Новостей не найдено</p></div>';
            pagination.innerHTML = '';
        }

        currentPage = page;

    } catch (error) {
        console.error('Error loading news:', error);
        container.innerHTML = '<div class="error"><i class="fas fa-exclamation-triangle"></i><p>Ошибка загрузки новостей</p></div>';
    }
}

// Создать карточку новости
function createNewsCard(news) {
    const date = formatDate(news.published_at || news.created_at);
    const contentExcerpt = news.content.length > 200 ?
        news.content.substring(0, 200) + '...' : news.content;

    // Проверяем права на редактирование/удаление
    const user = getCurrentUser();
    const canEdit = user && (news.author_id === user.id || hasRole('admin') || hasRole('chief_editor'));
    const canDelete = user && (news.author_id === user.id || hasRole('admin') || hasRole('moderator'));

    let actions = '';
    if (canEdit || canDelete) {
        actions = '<div class="news-card-actions">';
        if (canEdit) {
            actions += `<button onclick="editNews(${news.id})" class="btn-icon" title="Редактировать">
                <i class="fas fa-edit"></i>
            </button>`;
        }
        if (canDelete) {
            actions += `<button onclick="deleteNews(${news.id})" class="btn-icon btn-danger" title="Удалить">
                <i class="fas fa-trash"></i>
            </button>`;
        }
        actions += '</div>';
    }

    return `
        <article class="news-card">
            <span class="news-category">${news.category}</span>
            ${actions}
            <h3 class="news-title">
                <a href="/news/${news.id}">${news.title}</a>
            </h3>
            <p class="news-excerpt">${contentExcerpt}</p>
            <div class="news-meta">
                <span><i class="fas fa-user"></i> ${news.author ? news.author.full_name || news.author.username : 'Автор'}</span>
                <span><i class="fas fa-calendar"></i> ${date}</span>
                <span><i class="fas fa-comment"></i> ${news.comments_count || 0}</span>
                <span class="news-status status-${news.status}">
                    ${news.status === 'published' ? 'Опубликована' : news.status === 'draft' ? 'Черновик' : news.status}
                </span>
            </div>
        </article>
    `;
}

// Рендер пагинации
function renderPagination(totalPages, currentPage) {
    const pagination = document.getElementById('pagination');

    if (totalPages <= 1) {
        pagination.innerHTML = '';
        return;
    }

    let html = '<div class="pagination">';

    // Кнопка "Назад"
    if (currentPage > 1) {
        html += `<button onclick="loadNews(${currentPage - 1})" class="pagination-btn">
            <i class="fas fa-chevron-left"></i> Назад
        </button>`;
    }

    // Номера страниц
    for (let i = 1; i <= totalPages; i++) {
        if (i === currentPage) {
            html += `<button class="pagination-btn active">${i}</button>`;
        } else if (i === 1 || i === totalPages || (i >= currentPage - 2 && i <= currentPage + 2)) {
            html += `<button onclick="loadNews(${i})" class="pagination-btn">${i}</button>`;
        } else if (i === currentPage - 3 || i === currentPage + 3) {
            html += '<span class="pagination-ellipsis">...</span>';
        }
    }

    // Кнопка "Вперед"
    if (currentPage < totalPages) {
        html += `<button onclick="loadNews(${currentPage + 1})" class="pagination-btn">
            Вперед <i class="fas fa-chevron-right"></i>
        </button>`;
    }

    html += '</div>';
    pagination.innerHTML = html;
}

// Поиск новостей
function searchNews() {
    const searchInput = document.getElementById('search-input');
    const categoryFilter = document.getElementById('category-filter');
    const statusFilter = document.getElementById('status-filter');

    currentFilters = {};

    if (searchInput.value) {
        currentFilters.search = searchInput.value;
    }

    if (categoryFilter.value) {
        currentFilters.category = categoryFilter.value;
    }

    if (statusFilter.value) {
        currentFilters.status = statusFilter.value;
    }

    loadNews(1);
}

// Создание новости
function showCreateNewsModal() {
    const modal = document.getElementById('create-news-modal');
    modal.style.display = 'flex';
    document.body.style.overflow = 'hidden';
}

async function createNews(event) {
    event.preventDefault();

    const data = {
        title: document.getElementById('news-title').value,
        content: document.getElementById('news-content').value,
        category: document.getElementById('news-category').value,
        status: document.getElementById('news-status').value
    };

    try {
        await API.news.create(data);
        showNotification('Новость создана!', 'success');
        closeModal('create-news-modal');
        document.getElementById('create-news-form').reset();
        loadNews(currentPage);
    } catch (error) {
        handleApiError(error);
    }
}

// Редактирование новости
async function editNews(id) {
    showNotification('Функция редактирования в разработке', 'info');
}

// Удаление новости
async function deleteNews(id) {
    if (!confirmAction('Вы уверены, что хотите удалить эту новость?')) {
        return;
    }

    try {
        await API.news.delete(id);
        showNotification('Новость удалена', 'success');
        loadNews(currentPage);
    } catch (error) {
        handleApiError(error);
    }
}

// Загрузка категорий при загрузке страницы
document.addEventListener('DOMContentLoaded', async function() {
    loadNews(1);

    try {
        const data = await API.news.getCategories();
        const categorySelect = document.getElementById('category-filter');
        const newsCategorySelect = document.getElementById('news-category');

        if (data.categories) {
            // Заполняем фильтр
            data.categories.forEach(cat => {
                const option = document.createElement('option');
                option.value = cat;
                option.textContent = cat;
                categorySelect.appendChild(option);
            });

            // Заполняем форму создания
            data.categories.forEach(cat => {
                const option = document.createElement('option');
                option.value = cat;
                option.textContent = cat;
                newsCategorySelect.appendChild(option.cloneNode(true));
            });
        }
    } catch (error) {
        console.error('Error loading categories:', error);
    }

    // Обработчики изменений фильтров
    document.getElementById('category-filter').addEventListener('change', searchNews);
    document.getElementById('status-filter').addEventListener('change', searchNews);
    document.getElementById('search-input').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') searchNews();
    });
});
