/**
 * ========================================
 * Страница деталей новости
 * ========================================
 */

let currentNews = null;

// Загрузка новости
async function loadNewsDetail() {
    try {
        const data = await API.news.getById(NEWS_ID);
        currentNews = data.news;

        // Обновляем UI
        document.getElementById('author-name').textContent =
            currentNews.author.full_name || currentNews.author.username;
        document.getElementById('publish-date').textContent =
            formatDate(currentNews.published_at || currentNews.created_at);

        // Показываем кнопки редактирования если нужно
        showNewsActions(currentNews);

        // Загружаем комментарии
        loadComments();

    } catch (error) {
        handleApiError(error);
    }
}

// Показать кнопки действий
function showNewsActions(news) {
    const user = getCurrentUser();
    if (!user) return;

    const editBtn = document.getElementById('edit-news-btn');
    const deleteBtn = document.getElementById('delete-news-btn');
    const publishBtn = document.getElementById('publish-news-btn');
    const commentForm = document.getElementById('comment-form-container');

    // Кнопки редактирования и удаления
    if (news.author_id === user.id || hasRole('admin') || hasRole('chief_editor')) {
        if (editBtn) editBtn.style.display = 'inline-block';
    }

    if (news.author_id === user.id || hasRole('admin') || hasRole('moderator')) {
        if (deleteBtn) deleteBtn.style.display = 'inline-block';
    }

    // Кнопка публикации (для черновиков)
    if (news.status === 'draft' && hasPermission('news', 'publish')) {
        if (publishBtn) publishBtn.style.display = 'inline-block';
    }

    // Форма комментария
    if (hasRole('subscriber') || hasRole('reader') || hasRole('admin')) {
        if (commentForm) commentForm.style.display = 'block';
    }

    // Обработчики кнопок
    if (editBtn) {
        editBtn.onclick = () => showNotification('Редактирование в разработке', 'info');
    }

    if (deleteBtn) {
        deleteBtn.onclick = deleteNewsHandler;
    }

    if (publishBtn) {
        publishBtn.onclick = publishNewsHandler;
    }
}

// Удалить новость
async function deleteNewsHandler() {
    if (!confirmAction('Вы уверены, что хотите удалить эту новость?')) return;

    try {
        await API.news.delete(NEWS_ID);
        showNotification('Новость удалена', 'success');
        setTimeout(() => window.location.href = '/news', 1500);
    } catch (error) {
        handleApiError(error);
    }
}

// Опубликовать новость
async function publishNewsHandler() {
    try {
        await API.news.publish(NEWS_ID);
        showNotification('Новость опубликована!', 'success');
        setTimeout(() => window.location.reload(), 1500);
    } catch (error) {
        handleApiError(error);
    }
}

// Загрузка комментариев
async function loadComments() {
    const container = document.getElementById('comments-list');

    try {
        const data = await API.comments.getByNews(NEWS_ID);

        if (data.comments && data.comments.length > 0) {
            container.innerHTML = data.comments.map(comment => createCommentCard(comment)).join('');
        } else {
            container.innerHTML = '<p class="no-data">Комментариев пока нет. Будьте первым!</p>';
        }
    } catch (error) {
        console.error('Error loading comments:', error);
        container.innerHTML = '<p class="error">Ошибка загрузки комментариев</p>';
    }
}

// Создать карточку комментария
function createCommentCard(comment) {
    const date = formatRelativeTime(comment.created_at);
    const user = getCurrentUser();

    let deleteBtn = '';
    if (user && (comment.author_id === user.id || hasRole('admin') || hasRole('moderator'))) {
        deleteBtn = `<button onclick="deleteComment(${comment.id})" class="btn-icon btn-danger" title="Удалить">
            <i class="fas fa-trash"></i>
        </button>`;
    }

    return `
        <div class="comment-card">
            <div class="comment-header">
                <div class="comment-author">
                    <i class="fas fa-user-circle"></i>
                    <strong>${comment.author ? comment.author.username || comment.author.short_username : 'Автор'}</strong>
                </div>
                <div class="comment-meta">
                    <span class="comment-date">${date}</span>
                    ${deleteBtn}
                </div>
            </div>
            <div class="comment-content">${comment.content}</div>
        </div>
    `;
}

// Добавить комментарий
async function addComment(event) {
    event.preventDefault();

    const content = document.getElementById('comment-content').value;

    if (!content.trim()) {
        showNotification('Напишите комментарий', 'error');
        return;
    }

    try {
        await API.comments.create(NEWS_ID, content);
        showNotification('Комментарий добавлен!', 'success');
        document.getElementById('comment-form').reset();
        loadComments();
    } catch (error) {
        handleApiError(error);
    }
}

// Удалить комментарий
async function deleteComment(id) {
    if (!confirmAction('Удалить этот комментарий?')) return;

    try {
        await API.comments.delete(id);
        showNotification('Комментарий удален', 'success');
        loadComments();
    } catch (error) {
        handleApiError(error);
    }
}

// Инициализация
document.addEventListener('DOMContentLoaded', function() {
    loadNewsDetail();
});
