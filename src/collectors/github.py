"""
GitHub Trending 数据收集器
"""
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List

from src.collectors.base import BaseCollector
from src.models import Article


class GitHubTrendingCollector(BaseCollector):
    """GitHub Trending爬虫收集器"""

    def __init__(self, url: str = "https://github.com/trending", timeout: int = 30):
        super().__init__("GitHub Trending", timeout)
        self.url = url

    def collect(self) -> List[Article]:
        """收集GitHub Trending项目"""
        articles = []

        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }

        response = requests.get(self.url, headers=headers, timeout=self.timeout)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')
        repos = soup.find_all('article', class_='Box-row')

        for repo in repos[:30]:  # 取前30个
            try:
                # 提取项目信息
                h2 = repo.find('h2', class_='h3')
                if not h2:
                    continue

                repo_link = h2.find('a')
                if not repo_link:
                    continue

                repo_name = repo_link.get('href', '').strip('/')
                repo_url = f"https://github.com/{repo_name}"

                # 描述
                description_elem = repo.find('p', class_='col-9')
                description = description_elem.get_text(strip=True) if description_elem else ''

                # 语言
                language_elem = repo.find('span', itemprop='programmingLanguage')
                language = language_elem.get_text(strip=True) if language_elem else ''

                # 今日stars
                stars_elem = repo.find('span', class_='d-inline-block float-sm-right')
                stars_today = stars_elem.get_text(strip=True) if stars_elem else '0'

                # 构建文章对象
                article = Article(
                    title=repo_name,
                    url=repo_url,
                    source=self.name,
                    published_at=datetime.now(),
                    fetched_at=datetime.now(),
                    content_snippet=description,
                    metadata={
                        'language': language,
                        'stars_today': stars_today
                    }
                )
                articles.append(article)

            except Exception as e:
                self.logger.warning(f"解析GitHub项目失败: {e}")
                continue

        return articles
