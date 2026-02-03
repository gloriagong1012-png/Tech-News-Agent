# 科技资讯监控助手

一个自动收集国内外科技类讯息的助手，帮助你及时了解技术动态、行业新闻和前沿研究。

## 功能特性

- 🌐 **多数据源收集**：自动从9个国内外科技信息源收集资讯
  - 国外：Hacker News、GitHub Trending、arXiv
  - 国内：36氪、虎嗅、InfoQ中国、少数派、机器之心、雷锋网

- 📱 **Web界面**：简洁的Web界面浏览和筛选资讯
  - 按数据源筛选
  - 按分类筛选（官方媒体、社区讨论、学术研究、开源项目）
  - 按时间范围筛选
  - 搜索功能
  - 响应式设计，支持移动端

- 🏷️ **智能分类**：自动为文章分配分类标签
  - 📰 官方媒体：36氪、虎嗅、InfoQ中国、机器之心、雷锋网、少数派
  - 💬 社区讨论：Hacker News
  - 📚 学术研究：arXiv
  - 🐙 开源项目：GitHub Trending

- 🔔 **双通道通知**：发现新资讯时自动通知
  - macOS桌面通知
  - 邮件通知

- ⏰ **自动更新**：每小时自动抓取最新资讯

- 💾 **本地存储**：使用SQLite数据库本地存储，支持历史查询

## 系统要求

- macOS（用于桌面通知）
- Python 3.10+

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置

编辑 `config.yaml` 文件：

```yaml
# 如需启用邮件通知，配置SMTP信息
notification:
  email:
    enabled: true
    smtp_server: smtp.gmail.com
    smtp_port: 587
    sender: your-email@gmail.com
    password: your-app-password
    receiver: your-email@gmail.com
```

### 3. 启动程序

```bash
python main.py
```

程序启动后会：
- 自动创建数据库
- 立即执行一次数据收集
- 启动Web服务（默认端口8080）
- 每小时自动更新

### 4. 访问Web界面

打开浏览器访问：http://localhost:8080

在局域网其他设备访问：http://你的电脑IP:8080

## 命令行工具（可选）

```bash
# 查看最新资讯
python cli.py list

# 按数据源筛选
python cli.py list --source hackernews

# 查看统计信息
python cli.py stats

# 测试通知
python cli.py test-notification
```

## 项目结构

```
tech-news-monitor/
├── src/                    # 核心代码
│   ├── collectors/         # 数据收集器
│   ├── models.py          # 数据模型
│   ├── database.py        # 数据库操作
│   ├── notifier.py        # 通知服务
│   └── scheduler.py       # 定时任务
├── web/                   # Web应用
│   ├── app.py            # Flask应用
│   ├── templates/        # HTML模板
│   └── static/           # 静态资源
├── data/                 # 数据库文件
├── logs/                 # 日志文件
├── config.yaml           # 配置文件
├── main.py              # 主程序入口
└── cli.py               # 命令行工具
```

## 数据源说明

### 国外源

- **Hacker News**：技术社区热点讨论
- **GitHub Trending**：开源项目趋势
- **arXiv**：AI/ML领域最新论文（cs.AI, cs.LG, cs.CL）

### 国内源

- **36氪**：创业科技新闻
- **虎嗅**：深度商业观察
- **InfoQ中国**：技术文章和架构实践
- **少数派**：效率工具和数字生活
- **机器之心**：AI资讯和学术前沿
- **雷锋网**：AI科技新闻

## 配置说明

### 禁用某个数据源

在 `config.yaml` 中设置 `enabled: false`：

```yaml
sources:
  hackernews:
    enabled: false  # 禁用Hacker News
```

### 修改更新频率

```yaml
schedule:
  interval: 1800  # 改为30分钟（1800秒）
```

### 配置Gmail邮件通知

1. 登录Gmail账号
2. 启用两步验证
3. 生成应用专用密码
4. 在config.yaml中配置

## 常见问题

### Q: 如何停止程序？

A: 在终端按 `Ctrl+C` 即可优雅关闭。

### Q: 数据存储在哪里？

A: SQLite数据库文件位于 `data/news.db`。

### Q: 如何清空历史数据？

A: 删除 `data/news.db` 文件，程序会自动重新创建。

### Q: 邮件通知发送失败？

A: 检查SMTP配置是否正确，Gmail需要使用应用专用密码而非账号密码。

### Q: 某个数据源收集失败？

A: 单个数据源失败不影响其他源，查看日志文件 `logs/app.log` 了解详情。

## 开发计划

- [ ] 关键词匹配和智能推荐
- [ ] 更多数据源支持
- [ ] 数据导出功能
- [ ] 移动端应用

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！
