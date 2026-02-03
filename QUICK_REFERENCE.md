# 快速参考指南

## 文章分类功能

### 分类说明

系统会自动为每篇文章分配以下分类之一：

| 分类 | 图标 | 说明 | 数据源 |
|------|------|------|--------|
| 官方媒体 | 📰 | 官方科技媒体发布的新闻报道 | 36氪、虎嗅、InfoQ中国、机器之心、雷锋网、少数派 |
| 社区讨论 | 💬 | 技术社区的讨论和分享 | Hacker News |
| 学术研究 | 📚 | 学术论文和研究成果 | arXiv |
| 开源项目 | 🐙 | GitHub上的热门开源项目 | GitHub Trending |

### Web界面使用

1. **查看分类标签**
   - 每篇文章卡片上都会显示彩色分类标签
   - 不同分类使用不同颜色便于识别

2. **按分类筛选**
   - 在筛选栏选择"分类"下拉框
   - 选择想要查看的分类
   - 可以选择"全部分类"查看所有文章

3. **查看分类统计**
   - 分类筛选器会显示每个分类的文章数量
   - 例如：📰 官方媒体 (316)

### API使用

#### 获取指定分类的文章

```bash
# 获取官方媒体文章
curl "http://localhost:8888/api/articles?category=official-media"

# 获取社区讨论文章
curl "http://localhost:8888/api/articles?category=community"

# 获取学术研究文章
curl "http://localhost:8888/api/articles?category=academic"

# 获取开源项目文章
curl "http://localhost:8888/api/articles?category=open-source"
```

#### 获取多个分类的文章

```bash
# 同时获取官方媒体和学术研究
curl "http://localhost:8888/api/articles?category=official-media,academic"

# 同时获取社区讨论和开源项目
curl "http://localhost:8888/api/articles?category=community,open-source"
```

#### 组合筛选

```bash
# 按分类和时间范围筛选
curl "http://localhost:8888/api/articles?category=official-media&since=today"

# 按分类和数据源筛选
curl "http://localhost:8888/api/articles?category=official-media&source=36氪"

# 按分类搜索
curl "http://localhost:8888/api/articles?category=academic&search=AI"
```

#### 获取分类统计

```bash
curl "http://localhost:8888/api/stats"
```

返回示例：
```json
{
  "total": 505,
  "today": 159,
  "by_category": {
    "official-media": 316,
    "community": 101,
    "academic": 69,
    "open-source": 19
  },
  "by_source": {...},
  "last_update": "2026-02-03T23:00:56.437491",
  "next_update": "2026-02-04T00:00:56.437491"
}
```

## 其他功能

### 内容过滤

系统会自动过滤低质量内容：
- 标题少于15字的文章
- 快讯类内容
- 不包含关键技术词汇的文章

配置文件：`config.yaml` 中的 `content_filter` 部分

### 自动翻译

国外数据源的文章会自动翻译为中文：
- Hacker News
- GitHub Trending
- arXiv

配置文件：`config.yaml` 中的 `translator` 部分

### 通知功能

发现新文章时会自动通知：
- macOS桌面通知
- 邮件通知（需配置SMTP）

配置文件：`config.yaml` 中的 `notification` 部分

## 常见问题

### Q: 如何修改分类规则？

A: 编辑 `src/classifier.py` 中的 `CATEGORY_MAPPING` 字典。

### Q: 如何添加新的分类？

A: 需要修改以下文件：
1. `src/classifier.py` - 添加新分类到映射表
2. `web/templates/index.html` - 添加筛选选项
3. `web/static/js/main.js` - 添加标签样式
4. `web/static/css/style.css` - 添加颜色样式

### Q: 历史文章会自动分类吗？

A: 是的，系统启动时会自动为所有历史文章分配分类。

### Q: 分类会影响性能吗？

A: 不会，系统使用了数据库索引优化查询性能。

## 技术支持

如有问题，请查看：
- `README.md` - 完整文档
- `UPGRADE_SUMMARY.md` - 升级记录
- 日志文件 - 查看运行日志
