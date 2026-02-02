"""
Hacker News 数据收集器
"""
import requests
from datetime import datetime
from typing import List

from src.collectors.base import BaseCollector
from src.models import Article


class HackerNewsCollector(BaseCollector):
    """Hacker News API收集器"""

    def __init__(self, api_url: str = "https://hacker-news.firebaseio.com/v0", timeout: int = 30):
        super().__init__("Hacker News", timeout)
        self.api_url = api_url

    def collect(self) -> List[Article]:
        """收集Hacker News热门文章"""
        articles = []

        try:
            # 获取热门文章ID列表（前30个）
            top_stories_url = f"{self.api_url}/topstories.json"
            response = requests.get(top_stories_url, timeout=10)
            response.raise_for_status()
            story_ids = response.json()[:30]
        except Exception as e:
            self.logger.error(f"获取热门文章列表失败: {e}")
            return articles

        # 获取每篇文章的详细信息
        for story_id in story_ids:
            try:
                item_url = f"{self.api_url}/item/{story_id}.json"
                item_response = requests.get(item_url, timeout=5)
                item_response.raise_for_status()
                item = item_response.json()

                if not item or item.get('type') != 'story':
                    continue

                # 构建文章对象
                article = Article(
                    title=item.get('title', ''),
                    url=item.get('url') or f"https://news.ycombinator.com/item?id={story_id}",
                    source=self.name,
                    published_at=datetime.fromtimestamp(item.get('time', 0)) if item.get('time') else None,
                    fetched_at=datetime.now(),
                    author=item.get('by'),
                    metadata={
                        'points': item.get('score', 0),
                        'comments': item.get('descendants', 0),
                        'hn_id': story_id
                    }
                )
                articles.append(article)

            except requests.Timeout:
                self.logger.warning(f"获取文章 {story_id} 超时，跳过")
                continue
            except Exception as e:
                self.logger.warning(f"获取文章 {story_id} 失败: {e}")
                continue

        return articles
