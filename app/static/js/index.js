/**
 * ========================================
 * Главная страница
 * ========================================
 */

// Загрузка последних новостей
async function loadLatestNews() {
    const container = document.getElementById('latest-news');

    try {
        const response = await fetch('/api/news/?status=published&per_page=6');
        const data = await response.json();

        if (data.news && data.news.length > 0) {
            container.innerHTML = data.news.map(news => createNewsCard(news)).join('');
        } else {
            container.innerHTML = '<p class="no-data">Новостей пока нет</p>';
        }
    } catch (error) {
        console.error('Ошибка загрузки новостей:', error);
        container.innerHTML = '<p class="error">Ошибка загрузки новостей</p>';
    }
}

// Загрузка категорий
async function loadCategories() {
    const container = document.getElementById('categories');

    try {
        const response = await fetch('/api/news/categories');
        const data = await response.json();

        if (data.categories && data.categories.length > 0) {
            container.innerHTML = data.categories.map(category => `
                <a href="/news?category=${encodeURIComponent(category)}" class="category-card">
                    <i class="fas fa-folder"></i>
                    <span>${category}</span>
                </a>
            `).join('');
        } else {
            container.innerHTML = '<p class="no-data">Категорий пока нет</p>';
        }
    } catch (error) {
        console.error('Ошибка загрузки категорий:', error);
        container.innerHTML = '<p class="error">Ошибка загрузки категорий</p>';
    }
}

// Загрузка статистики
function loadStats() {
    // Заглушка для статистики
    document.getElementById('stat-news').textContent = '150+';
    document.getElementById('stat-users').textContent = '50+';
    document.getElementById('stat-comments').textContent = '500+';
}

// Создать карточку новости
function createNewsCard(news) {
    const date = new Date(news.published_at || news.created_at).toLocaleDateString('ru-RU', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });

    const excerpt = news.content.length > 150 ?
        news.content.substring(0, 150) + '...' : news.content;

    return `
        <article class="news-card">
            <span class="news-category">${news.category}</span>
            <h3 class="news-title">
                <a href="/news/${news.id}">${news.title}</a>
            </h3>
            <p class="news-excerpt">${excerpt}</p>
            <div class="news-meta">
                <span><i class="fas fa-user"></i> ${news.author ? (news.author.full_name || news.author.username) : 'Автор'}</span>
                <span><i class="fas fa-calendar"></i> ${date}</span>
                <span><i class="fas fa-comment"></i> ${news.comments_count || 0}</span>
            </div>
        </article>
    `;
}

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    loadLatestNews();
    loadCategories();
    loadStats();
});
