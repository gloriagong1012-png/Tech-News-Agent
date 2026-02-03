"""
文章分类器模块
"""
import logging
from typing import Dict

logger = logging.getLogger(__name__)


class ArticleClassifier:
    """文章分类器"""

    # 数据源到分类的映射
    CATEGORY_MAPPING: Dict[str, str] = {
        '36氪': 'official-media',
        '虎嗅': 'official-media',
        'InfoQ中国': 'official-media',
        '机器之心': 'official-media',
        '雷锋网': 'official-media',
        '少数派': 'official-media',
        'Hacker News': 'community',
        'arXiv': 'academic',
        'GitHub Trending': 'open-source',
    }

    # 分类的中文标签
    CATEGORY_LABELS: Dict[str, str] = {
        'official-media': '官方媒体',
        'community': '社区讨论',
        'academic': '学术研究',
        'open-source': '开源项目',
    }

    # 分类的图标
    CATEGORY_ICONS: Dict[str, str] = {
        'official-media': '📰',
        'community': '💬',
        'academic': '📚',
        'open-source': '🐙',
    }

    def __init__(self):
        """初始化分类器"""
        logger.info(f"初始化文章分类器，支持 {len(self.CATEGORY_MAPPING)} 个数据源")

    def classify_by_source(self, source: str) -> str:
        """
        根据数据源返回分类

        Args:
            source: 数据源名称

        Returns:
            分类标识符（official-media, community, academic, open-source）
        """
        category = self.CATEGORY_MAPPING.get(source, 'community')

        if source not in self.CATEGORY_MAPPING:
            logger.warning(f"未识别的数据源: {source}，使用默认分类: community")

        return category

    def get_category_label(self, category: str) -> str:
        """
        获取分类的中文标签

        Args:
            category: 分类标识符

        Returns:
            中文标签
        """
        return self.CATEGORY_LABELS.get(category, '未知分类')

    def get_category_icon(self, category: str) -> str:
        """
        获取分类的图标

        Args:
            category: 分类标识符

        Returns:
            图标emoji
        """
        return self.CATEGORY_ICONS.get(category, '📄')

    def get_all_categories(self) -> Dict[str, Dict[str, str]]:
        """
        获取所有分类的信息

        Returns:
            分类信息字典，包含标签和图标
        """
        return {
            category: {
                'label': self.get_category_label(category),
                'icon': self.get_category_icon(category)
            }
            for category in self.CATEGORY_LABELS.keys()
        }
