"""
arXiv 数据收集器
"""
import requests
from datetime import datetime, timedelta
from typing import List
import xml.etree.ElementTree as ET

from src.collectors.base import BaseCollector
from src.models import Article


class ArXivCollector(BaseCollector):
    """arXiv API收集器"""

    def __init__(
        self,
        api_url: str = "https://export.arxiv.org/api/query",
        categories: List[str] = None,
        timeout: int = 30
    ):
        super().__init__("arXiv", timeout)
        self.api_url = api_url
        self.categories = categories or ['cs.AI', 'cs.LG', 'cs.CL']

    def collect(self) -> List[Article]:
        """收集arXiv最新论文"""
        articles = []

        for category in self.categories:
            try:
                # 查询最近7天的论文
                query = f"cat:{category}"
                params = {
                    'search_query': query,
                    'sortBy': 'submittedDate',
                    'sortOrder': 'descending',
                    'max_results': 10  # 每个分类取10篇
                }

                response = requests.get(self.api_url, params=params, timeout=self.timeout)
                response.raise_for_status()

                # 解析XML
                root = ET.fromstring(response.content)
                ns = {'atom': 'http://www.w3.org/2005/Atom'}

                for entry in root.findall('atom:entry', ns):
                    try:
                        title = entry.find('atom:title', ns).text.strip()
                        link = entry.find('atom:id', ns).text.strip()
                        summary = entry.find('atom:summary', ns).text.strip()
                        published = entry.find('atom:published', ns).text.strip()

                        # 作者
                        authors = []
                        for author in entry.findall('atom:author', ns):
                            name = author.find('atom:name', ns)
                            if name is not None:
                                authors.append(name.text.strip())

                        # 构建文章对象
                        article = Article(
                            title=title,
                            url=link,
                            source=self.name,
                            published_at=datetime.fromisoformat(published.replace('Z', '+00:00')),
                            fetched_at=datetime.now(),
                            content_snippet=summary[:200] + '...' if len(summary) > 200 else summary,
                            author=', '.join(authors[:3]) if authors else None,
                            metadata={
                                'category': category,
                                'authors_count': len(authors)
                            }
                        )
                        articles.append(article)

                    except Exception as e:
                        self.logger.warning(f"解析arXiv论文失败: {e}")
                        continue

            except Exception as e:
                self.logger.warning(f"收集arXiv分类 {category} 失败: {e}")
                continue

        return articles
