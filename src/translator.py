"""
自动翻译模块
"""
import logging
import time
from typing import Optional
import translators as ts


logger = logging.getLogger(__name__)


class Translator:
    """翻译器"""

    def __init__(self, config: dict):
        """
        初始化翻译器

        Args:
            config: 翻译配置
        """
        self.enabled = config.get('enabled', True)
        self.engine = config.get('engine', 'bing')  # 默认使用Bing翻译
        self.target_sources = config.get('target_sources', [
            'Hacker News',
            'GitHub Trending',
            'arXiv'
        ])
        self.retry_count = config.get('retry_count', 2)
        self.retry_delay = config.get('retry_delay', 1)

        logger.info(f"翻译器初始化完成 - 启用: {self.enabled}, 引擎: {self.engine}")
        logger.info(f"  目标数据源: {', '.join(self.target_sources)}")

    def should_translate(self, source: str) -> bool:
        """
        判断是否需要翻译

        Args:
            source: 数据源名称

        Returns:
            是否需要翻译
        """
        if not self.enabled:
            return False
        return source in self.target_sources

    def translate_text(self, text: str, max_length: int = 5000) -> Optional[str]:
        """
        翻译文本

        Args:
            text: 要翻译的文本
            max_length: 最大长度限制

        Returns:
            翻译后的文本，失败返回None
        """
        if not text or not text.strip():
            return None

        # 限制长度
        if len(text) > max_length:
            text = text[:max_length]

        # 重试机制
        for attempt in range(self.retry_count + 1):
            try:
                # 使用translators库进行翻译
                translated = ts.translate_text(
                    query_text=text,
                    translator=self.engine,
                    from_language='en',
                    to_language='zh'
                )

                if translated and translated.strip():
                    return translated.strip()

            except Exception as e:
                if attempt < self.retry_count:
                    logger.warning(f"翻译失败，重试 {attempt + 1}/{self.retry_count}: {e}")
                    time.sleep(self.retry_delay)
                else:
                    logger.error(f"翻译失败: {e}")

        return None

    def translate_title(self, title: str) -> Optional[str]:
        """
        翻译标题

        Args:
            title: 标题

        Returns:
            翻译后的标题
        """
        return self.translate_text(title, max_length=500)

    def translate_content(self, content: str) -> Optional[str]:
        """
        翻译内容摘要

        Args:
            content: 内容摘要

        Returns:
            翻译后的内容
        """
        return self.translate_text(content, max_length=2000)

    def translate_article(self, article, source: str) -> None:
        """
        翻译文章（就地修改）

        Args:
            article: 文章对象
            source: 数据源名称
        """
        if not self.should_translate(source):
            return

        # 翻译标题
        if article.title:
            translated_title = self.translate_title(article.title)
            if translated_title:
                # 保存原标题到metadata
                if not article.metadata:
                    article.metadata = {}
                article.metadata['original_title'] = article.title
                article.title = translated_title
                logger.debug(f"标题已翻译: {article.metadata['original_title'][:50]}... -> {translated_title[:50]}...")

        # 翻译内容摘要
        if article.content_snippet:
            translated_content = self.translate_content(article.content_snippet)
            if translated_content:
                # 保存原内容到metadata
                if not article.metadata:
                    article.metadata = {}
                article.metadata['original_content'] = article.content_snippet
                article.content_snippet = translated_content
                logger.debug(f"内容已翻译")

    def translate_articles(self, articles: list, source: str) -> list:
        """
        批量翻译文章

        Args:
            articles: 文章列表
            source: 数据源名称

        Returns:
            翻译后的文章列表
        """
        if not self.should_translate(source):
            return articles

        translated_count = 0
        for article in articles:
            try:
                self.translate_article(article, source)
                translated_count += 1
                # 避免请求过快
                time.sleep(0.1)
            except Exception as e:
                logger.error(f"翻译文章失败: {e}")
                continue

        if translated_count > 0:
            logger.info(f"已翻译 {translated_count}/{len(articles)} 篇文章")

        return articles
