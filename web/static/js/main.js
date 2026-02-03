// 全局状态
let currentOffset = 0;
let currentSources = []; // 改为数组支持多选
let currentCategories = []; // 改为数组支持多选
let currentTimeRange = '24h';
let currentSearch = '';

// 页面加载时初始化
document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    loadSources();
    loadArticles();

    // 定时刷新统计信息（每分钟）
    setInterval(loadStats, 60000);

    // 绑定事件
    document.getElementById('refresh-btn').addEventListener('click', handleRefresh);
    document.getElementById('time-filter').addEventListener('change', handleFilterChange);
    document.getElementById('search-btn').addEventListener('click', handleSearch);
    document.getElementById('search-input').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            handleSearch();
        }
    });
    document.getElementById('load-more').addEventListener('click', loadMoreArticles);

    // 绑定分类标签点击事件
    document.querySelectorAll('.category-tag').forEach(tag => {
        tag.addEventListener('click', handleCategoryTagClick);
    });
});

// 加载统计信息
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();

        document.getElementById('today-count').textContent = data.today;
        document.getElementById('total-count').textContent = data.total;
        document.getElementById('last-update').textContent =
            data.last_update ? formatTime(data.last_update) : '-';
        document.getElementById('next-update').textContent =
            data.next_update ? formatTime(data.next_update) : '-';

        // 更新分类标签中的数量显示
        if (data.by_category) {
            updateCategoryTagCounts(data.by_category);
        }
    } catch (error) {
        console.error('加载统计信息失败:', error);
    }
}

// 更新分类标签中的数量显示
function updateCategoryTagCounts(categoryStats) {
    const categoryMapping = {
        'official-media': '📰 官方媒体',
        'community': '💬 社区讨论',
        'academic': '📚 学术研究',
        'open-source': '🐙 开源项目'
    };

    document.querySelectorAll('.category-tag').forEach(tag => {
        const category = tag.dataset.category;
        if (category && categoryMapping[category]) {
            const count = categoryStats[category] || 0;
            tag.textContent = `${categoryMapping[category]} (${count})`;
        }
    });
}

// 加载数据源列表
async function loadSources() {
    try {
        const response = await fetch('/api/sources');
        const data = await response.json();

        const container = document.getElementById('source-filters');

        // 为每个数据源创建标签按钮
        data.sources.forEach(source => {
            const tag = document.createElement('button');
            tag.className = 'source-tag';
            tag.dataset.source = source.name;
            tag.textContent = `${getSourceIcon(source.name)} ${source.name} (${source.count})`;
            tag.addEventListener('click', handleSourceTagClick);
            container.appendChild(tag);
        });
    } catch (error) {
        console.error('加载数据源失败:', error);
    }
}

// 加载文章列表
async function loadArticles(append = false) {
    try {
        const params = new URLSearchParams({
            source: currentSources.join(','), // 多个数据源用逗号连接
            category: currentCategories.join(','), // 多个分类用逗号连接
            since: currentTimeRange,
            limit: 20,
            offset: append ? currentOffset : 0
        });

        if (currentSearch) {
            params.append('search', currentSearch);
        }

        const response = await fetch(`/api/articles?${params}`);
        const data = await response.json();

        const container = document.getElementById('articles-container');

        if (!append) {
            container.innerHTML = '';
            currentOffset = 0;
        }

        if (data.articles.length === 0) {
            if (!append) {
                container.innerHTML = '<div class="no-data">暂无数据</div>';
            }
            document.getElementById('load-more').style.display = 'none';
            return;
        }

        data.articles.forEach(article => {
            container.appendChild(createArticleCard(article));
        });

        currentOffset += data.articles.length;

        // 显示/隐藏"加载更多"按钮
        const loadMoreBtn = document.getElementById('load-more');
        loadMoreBtn.style.display =
            currentOffset < data.total ? 'block' : 'none';

    } catch (error) {
        console.error('加载文章失败:', error);
        document.getElementById('articles-container').innerHTML =
            '<div class="error">加载失败，请刷新重试</div>';
    }
}

// 创建文章卡片
function createArticleCard(article) {
    const card = document.createElement('div');
    card.className = 'article-card';

    const icon = getSourceIcon(article.source);
    const categoryLabel = getCategoryLabel(article.category);
    const relativeTime = formatTime(article.published_at || article.fetched_at);
    const fullTime = formatFullTime(article.published_at || article.fetched_at);

    let metadataHtml = '';
    if (article.metadata) {
        metadataHtml = '<div class="article-meta">';
        if (article.metadata.points) {
            metadataHtml += `<span>👍 ${article.metadata.points} points</span>`;
        }
        if (article.metadata.comments) {
            metadataHtml += `<span>💬 ${article.metadata.comments} comments</span>`;
        }
        if (article.metadata.stars_today) {
            metadataHtml += `<span>⭐ ${article.metadata.stars_today} stars today</span>`;
        }
        if (article.metadata.language) {
            metadataHtml += `<span>📝 ${article.metadata.language}</span>`;
        }
        metadataHtml += '</div>';
    }

    card.innerHTML = `
        <div class="article-header">
            <span class="article-source">${icon} ${article.source}</span>
            ${categoryLabel}
            <span class="article-time" title="${fullTime}">${relativeTime}</span>
        </div>
        <div class="article-body">
            <h3 class="article-title">
                <a href="${article.url}" target="_blank">${escapeHtml(article.title)}</a>
            </h3>
            ${article.content_snippet ?
                `<p class="article-snippet">${escapeHtml(article.content_snippet)}</p>` : ''}
            ${metadataHtml}
        </div>
        <div class="article-footer">
            <span class="article-publish-time">📅 发布时间: ${fullTime}</span>
            <a href="${article.url}" target="_blank" class="article-link">
                🔗 查看原文
            </a>
        </div>
    `;

    return card;
}

// 工具函数：获取数据源图标
function getSourceIcon(source) {
    const icons = {
        'Hacker News': '📰',
        'GitHub Trending': '🐙',
        '36氪': '📱',
        '虎嗅': '🐯',
        'InfoQ中国': '💻',
        '少数派': '✨',
        '机器之心': '🤖',
        '雷锋网': '⚡',
        'arXiv': '📚'
    };
    return icons[source] || '📄';
}

// 工具函数：获取分类标签
function getCategoryLabel(category) {
    const labels = {
        'official-media': { icon: '📰', text: '官方媒体', class: 'official-media' },
        'community': { icon: '💬', text: '社区讨论', class: 'community' },
        'academic': { icon: '📚', text: '学术研究', class: 'academic' },
        'open-source': { icon: '🐙', text: '开源项目', class: 'open-source' }
    };

    const label = labels[category] || { icon: '📄', text: '未分类', class: 'unknown' };
    return `<span class="article-category category-${label.class}">${label.icon} ${label.text}</span>`;
}

// 工具函数：格式化时间
function formatTime(timestamp) {
    if (!timestamp) return '-';

    const date = new Date(timestamp);
    const now = new Date();
    const diff = now - date;

    if (diff < 60000) { // 1分钟内
        return '刚刚';
    } else if (diff < 3600000) { // 1小时内
        return `${Math.floor(diff / 60000)}分钟前`;
    } else if (diff < 86400000) { // 24小时内
        return `${Math.floor(diff / 3600000)}小时前`;
    } else if (diff < 604800000) { // 7天内
        return `${Math.floor(diff / 86400000)}天前`;
    } else {
        return date.toLocaleDateString('zh-CN');
    }
}

// 工具函数：格式化完整时间
function formatFullTime(timestamp) {
    if (!timestamp) return '-';

    const date = new Date(timestamp);
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    const hours = String(date.getHours()).padStart(2, '0');
    const minutes = String(date.getMinutes()).padStart(2, '0');

    return `${year}-${month}-${day} ${hours}:${minutes}`;
}

// 工具函数：转义HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 事件处理：刷新
async function handleRefresh() {
    const btn = document.getElementById('refresh-btn');
    btn.disabled = true;
    btn.textContent = '刷新中...';

    try {
        // 触发后台收集
        const response = await fetch('/api/refresh', {
            method: 'POST'
        });
        const data = await response.json();

        if (response.ok) {
            // 刷新统计和列表
            await loadStats();
            await loadArticles();
            alert('刷新成功！');
        } else {
            alert(data.message || '刷新失败');
        }
    } catch (error) {
        console.error('刷新失败:', error);
        alert('刷新失败，请稍后重试');
    } finally {
        btn.disabled = false;
        btn.textContent = '🔄 刷新';
    }
}

// 事件处理：筛选变化
function handleFilterChange() {
    currentTimeRange = document.getElementById('time-filter').value;
    loadArticles();
}

// 事件处理：数据源标签点击
function handleSourceTagClick(event) {
    const tag = event.currentTarget;
    const source = tag.dataset.source;

    if (source === '') {
        // 点击"全部"，清空所有选择
        currentSources = [];
        document.querySelectorAll('.source-tag').forEach(t => {
            t.classList.remove('active');
        });
        tag.classList.add('active');
    } else {
        // 移除"全部"的选中状态
        document.querySelector('.source-tag[data-source=""]').classList.remove('active');

        // 切换当前标签的选中状态
        if (currentSources.includes(source)) {
            // 取消选中
            currentSources = currentSources.filter(s => s !== source);
            tag.classList.remove('active');

            // 如果没有选中任何数据源，自动选中"全部"
            if (currentSources.length === 0) {
                document.querySelector('.source-tag[data-source=""]').classList.add('active');
            }
        } else {
            // 选中
            currentSources.push(source);
            tag.classList.add('active');
        }
    }

    loadArticles();
}

// 事件处理：分类标签点击
function handleCategoryTagClick(event) {
    const tag = event.currentTarget;
    const category = tag.dataset.category;

    if (category === '') {
        // 点击"全部"，清空所有选择
        currentCategories = [];
        document.querySelectorAll('.category-tag').forEach(t => {
            t.classList.remove('active');
        });
        tag.classList.add('active');
    } else {
        // 移除"全部"的选中状态
        document.querySelector('.category-tag[data-category=""]').classList.remove('active');

        // 切换当前标签的选中状态
        if (currentCategories.includes(category)) {
            // 取消选中
            currentCategories = currentCategories.filter(c => c !== category);
            tag.classList.remove('active');

            // 如果没有选中任何分类，自动选中"全部"
            if (currentCategories.length === 0) {
                document.querySelector('.category-tag[data-category=""]').classList.add('active');
            }
        } else {
            // 选中
            currentCategories.push(category);
            tag.classList.add('active');
        }
    }

    loadArticles();
}

// 事件处理：搜索
function handleSearch() {
    currentSearch = document.getElementById('search-input').value.trim();
    loadArticles();
}

// 事件处理：加载更多
function loadMoreArticles() {
    loadArticles(true);
}


