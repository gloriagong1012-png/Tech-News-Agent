"""
数据收集器基类
"""
from abc import ABC, abstractmethod
from typing import List
import logging

from src.models import Article


logger = logging.getLogger(__name__)


class BaseCollector(ABC):
    """数据收集器抽象基类"""

    def __init__(self, name: str, timeout: int = 30):
        """
        初始化收集器

        Args:
            name: 数据源名称
            timeout: 请求超时时间（秒）
        """
        self.name = name
        self.timeout = timeout
        self.logger = logging.getLogger(f"{__name__}.{name}")

    @abstractmethod
    def collect(self) -> List[Article]:
        """
        收集数据

        Returns:
            文章列表
        """
        pass

    def safe_collect(self) -> List[Article]:
        """
        安全收集数据，包含异常处理

        Returns:
            文章列表，失败返回空列表
        """
        try:
            self.logger.info(f"开始收集 {self.name} 数据...")
            articles = self.collect()
            self.logger.info(f"{self.name} 收集完成，获取 {len(articles)} 篇文章")
            return articles
        except Exception as e:
            self.logger.error(f"{self.name} 收集失败: {e}", exc_info=True)
            return []
