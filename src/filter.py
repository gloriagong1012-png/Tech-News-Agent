"""
内容质量过滤器
"""
import re
import logging
from typing import List, Dict, Any, Optional
from src.models import Article


logger = logging.getLogger(__name__)


class ContentFilter:
    """内容质量过滤器"""

    def __init__(self, config: Dict[str, Any]):
        """
        初始化过滤器

        Args:
            config: 过滤配置
        """
        self.config = config
        self.enabled = config.get('enabled', True)

        # 质量过滤配置
        quality_config = config.get('quality', {})
        self.min_title_length = quality_config.get('min_title_length', 10)
        self.min_content_length = quality_config.get('min_content_length', 20)
        self.require_content = quality_config.get('require_content', False)

        # 关键词配置
        keyword_config = config.get('keywords', {})
        self.whitelist = keyword_config.get('whitelist', [])
        self.blacklist = keyword_config.get('blacklist', [])
        self.whitelist_score = keyword_config.get('whitelist_score', 10)
        self.blacklist_score = keyword_config.get('blacklist_score', -20)
        self.min_score = keyword_config.get('min_score', 0)

        # 快讯过滤配置
        self.filter_flash_news = config.get('filter_flash_news', True)
        self.flash_keywords = ['快讯', '消息', '讯', '报道称']

        logger.info(f"内容过滤器初始化完成 - 启用: {self.enabled}")
        logger.info(f"  质量过滤: 标题>={self.min_title_length}字, 内容>={self.min_content_length}字")
        logger.info(f"  关键词: 白名单{len(self.whitelist)}个, 黑名单{len(self.blacklist)}个")
        logger.info(f"  最低分数: {self.min_score}")

    def filter_article(self, article: Article) -> bool:
        """
        判断文章是否应该被保留

        Args:
            article: 文章对象

        Returns:
            True表示保留，False表示过滤掉
        """
        if not self.enabled:
            return True

        # 1. 基础质量检查
        if not self._check_quality(article):
            return False

        # 2. 快讯过滤
        if self.filter_flash_news and self._is_flash_news(article):
            logger.debug(f"过滤快讯: {article.title}")
            return False

        # 3. 关键词评分
        score = self._calculate_score(article)
        if score < self.min_score:
            logger.debug(f"评分过低({score}): {article.title}")
            return False

        return True

    def _check_quality(self, article: Article) -> bool:
        """检查基础质量"""
        # 检查标题长度
        if len(article.title) < self.min_title_length:
            logger.debug(f"标题过短({len(article.title)}字): {article.title}")
            return False

        # 检查是否需要内容
        if self.require_content:
            if not article.content_snippet:
                logger.debug(f"缺少内容: {article.title}")
                return False
            if len(article.content_snippet) < self.min_content_length:
                logger.debug(f"内容过短({len(article.content_snippet)}字): {article.title}")
                return False

        return True

    def _is_flash_news(self, article: Article) -> bool:
        """判断是否为快讯"""
        title = article.title

        # 检查标题中是否包含快讯关键词
        for keyword in self.flash_keywords:
            if keyword in title:
                return True

        # 检查URL中是否包含newsflashes（36氪快讯特征）
        if 'newsflashes' in article.url:
            return True

        # 检查标题是否过短且包含特定符号（通常是快讯）
        if len(title) < 20 and ('|' in title or '：' in title):
            return True

        return False

    def _calculate_score(self, article: Article) -> int:
        """
        计算文章评分

        Returns:
            评分，分数越高质量越好
        """
        score = 0
        title = article.title.lower()
        content = (article.content_snippet or '').lower()
        text = title + ' ' + content

        # 白名单关键词加分
        for keyword in self.whitelist:
            keyword_lower = keyword.lower()
            if keyword_lower in text:
                score += self.whitelist_score
                logger.debug(f"匹配白名单'{keyword}': +{self.whitelist_score}分")

        # 黑名单关键词扣分
        for keyword in self.blacklist:
            keyword_lower = keyword.lower()
            if keyword_lower in text:
                score += self.blacklist_score
                logger.debug(f"匹配黑名单'{keyword}': {self.blacklist_score}分")

        return score

    def filter_articles(self, articles: List[Article]) -> List[Article]:
        """
        批量过滤文章

        Args:
            articles: 文章列表

        Returns:
            过滤后的文章列表
        """
        if not self.enabled:
            return articles

        original_count = len(articles)
        filtered_articles = [article for article in articles if self.filter_article(article)]
        filtered_count = original_count - len(filtered_articles)

        if filtered_count > 0:
            logger.info(f"过滤了 {filtered_count}/{original_count} 篇文章")

        return filtered_articles

    def get_article_score(self, article: Article) -> int:
        """
        获取文章评分（用于排序）

        Args:
            article: 文章对象

        Returns:
            评分
        """
        return self._calculate_score(article)
