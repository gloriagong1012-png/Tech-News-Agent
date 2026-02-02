"""
RSS 通用数据收集器
"""
import feedparser
from datetime import datetime
from typing import List, Dict, Any
import time

from src.collectors.base import BaseCollector
from src.models import Article


class RSSCollector(BaseCollector):
    """通用RSS收集器"""

    def __init__(self, name: str, url: str, timeout: int = 30):
        super().__init__(name, timeout)
        self.url = url

    def collect(self) -> List[Article]:
        """收集RSS源文章"""
        articles = []

        # 解析RSS feed
        feed = feedparser.parse(self.url)

        if feed.bozo:
            # RSS解析出错
            self.logger.warning(f"RSS解析警告: {feed.bozo_exception}")

        # 处理每个条目
        for entry in feed.entries[:30]:  # 取前30条
            try:
                # 标题
                title = entry.get('title', '').strip()
                if not title:
                    continue

                # URL
                url = entry.get('link', '').strip()
                if not url:
                    continue

                # 发布时间
                published_at = None
                if hasattr(entry, 'published_parsed') and entry.published_parsed:
                    published_at = datetime.fromtimestamp(time.mktime(entry.published_parsed))
                elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                    published_at = datetime.fromtimestamp(time.mktime(entry.updated_parsed))

                # 摘要
                summary = entry.get('summary', '') or entry.get('description', '')
                if summary:
                    # 清理HTML标签
                    from html import unescape
                    summary = unescape(summary)
                    # 限制长度
                    if len(summary) > 200:
                        summary = summary[:200] + '...'

                # 作者
                author = entry.get('author', None)

                # 构建文章对象
                article = Article(
                    title=title,
                    url=url,
                    source=self.name,
                    published_at=published_at or datetime.now(),
                    fetched_at=datetime.now(),
                    content_snippet=summary,
                    author=author
                )
                articles.append(article)

            except Exception as e:
                self.logger.warning(f"解析RSS条目失败: {e}")
                continue

        return articles


# 预定义的国内RSS源收集器
class RSS36KrCollector(RSSCollector):
    """36氪RSS收集器"""
    def __init__(self, timeout: int = 30):
        super().__init__("36氪", "https://36kr.com/feed", timeout)


class RSSHuxiuCollector(RSSCollector):
    """虎嗅RSS收集器"""
    def __init__(self, timeout: int = 30):
        super().__init__("虎嗅", "https://www.huxiu.com/rss/0.xml", timeout)


class RSSInfoQCollector(RSSCollector):
    """InfoQ中国RSS收集器"""
    def __init__(self, timeout: int = 30):
        super().__init__("InfoQ中国", "https://www.infoq.cn/feed", timeout)


class RSSSspaiCollector(RSSCollector):
    """少数派RSS收集器"""
    def __init__(self, timeout: int = 30):
        super().__init__("少数派", "https://sspai.com/feed", timeout)


class RSSJiqizhixinCollector(RSSCollector):
    """机器之心RSS收集器"""
    def __init__(self, timeout: int = 30):
        super().__init__("机器之心", "https://www.jiqizhixin.com/rss", timeout)


class RSSLeiphoneCollector(RSSCollector):
    """雷锋网RSS收集器"""
    def __init__(self, timeout: int = 30):
        super().__init__("雷锋网", "https://www.leiphone.com/feed", timeout)
