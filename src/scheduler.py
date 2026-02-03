"""
定时任务调度器
"""
import threading
import time
import signal
import logging
from datetime import datetime
from typing import List, Optional

from src.database import Database
from src.models import Article, Source
from src.notifier import Notifier
from src.filter import ContentFilter
from src.translator import Translator
from src.classifier import ArticleClassifier
from src.collectors.hackernews import HackerNewsCollector
from src.collectors.github import GitHubTrendingCollector
from src.collectors.arxiv import ArXivCollector
from src.collectors.rss import (
    RSS36KrCollector,
    RSSHuxiuCollector,
    RSSInfoQCollector,
    RSSSspaiCollector,
    RSSJiqizhixinCollector,
    RSSLeiphoneCollector
)


logger = logging.getLogger(__name__)


class Scheduler:
    """定时任务调度器"""

    def __init__(self, db: Database, notifier: Notifier, interval: int = 3600, filter_config: dict = None, translator_config: dict = None):
        """
        初始化调度器

        Args:
            db: 数据库实例
            notifier: 通知服务实例
            interval: 执行间隔（秒）
            filter_config: 过滤器配置
            translator_config: 翻译器配置
        """
        self.db = db
        self.notifier = notifier
        self.interval = interval
        self.running = False
        self.thread: Optional[threading.Thread] = None
        self.lock = threading.Lock()  # 防止重复执行
        self.is_collecting = False

        # 初始化内容过滤器
        self.content_filter = ContentFilter(filter_config or {})

        # 初始化翻译器
        self.translator = Translator(translator_config or {})

        # 初始化分类器
        self.classifier = ArticleClassifier()

        # 初始化收集器
        self.collectors = [
            HackerNewsCollector(),
            GitHubTrendingCollector(),
            ArXivCollector(),
            RSS36KrCollector(),
            RSSHuxiuCollector(),
            RSSInfoQCollector(),
            RSSSspaiCollector(),
            RSSJiqizhixinCollector(),
            RSSLeiphoneCollector(),
        ]

        # 初始化数据源记录
        self._init_sources()

    def _init_sources(self):
        """初始化数据源记录"""
        for collector in self.collectors:
            source = Source(
                name=collector.name,
                type='api' if 'API' in collector.__class__.__name__ else 'rss',
                url='',
                is_active=True
            )
            self.db.insert_or_update_source(source)

    def collect_all(self) -> List[Article]:
        """
        执行所有数据源的收集任务

        Returns:
            新收集的文章列表
        """
        # 检查是否正在收集
        with self.lock:
            if self.is_collecting:
                logger.warning("收集任务正在执行中，跳过本次触发")
                return []
            self.is_collecting = True

        try:
            logger.info("=" * 60)
            logger.info("开始执行数据收集任务")
            start_time = time.time()

            all_new_articles = []

            # 遍历所有收集器
            for collector in self.collectors:
                try:
                    # 收集数据
                    articles = collector.safe_collect()

                    # 翻译文章（国外数据源）
                    articles = self.translator.translate_articles(articles, collector.name)

                    # 为文章添加分类
                    for article in articles:
                        article.category = self.classifier.classify_by_source(article.source)

                    # 应用内容过滤器
                    filtered_articles = self.content_filter.filter_articles(articles)
                    filtered_count = len(articles) - len(filtered_articles)

                    # 插入数据库
                    new_count = 0
                    for article in filtered_articles:
                        article_id = self.db.insert_article(article)
                        if article_id:
                            article.id = article_id
                            all_new_articles.append(article)
                            new_count += 1

                    logger.info(f"{collector.name}: 收集 {len(articles)} 篇，过滤 {filtered_count} 篇，新增 {new_count} 篇")

                    # 更新数据源状态
                    self.db.update_source_fetch_success(collector.name)

                except Exception as e:
                    logger.error(f"{collector.name} 收集失败: {e}", exc_info=True)
                    self.db.update_source_fetch_error(collector.name)

            # 发送通知
            if all_new_articles:
                logger.info(f"共收集到 {len(all_new_articles)} 篇新文章")

                # 统计分类信息
                category_stats = {}
                for article in all_new_articles:
                    category = article.category
                    category_stats[category] = category_stats.get(category, 0) + 1

                # 输出分类统计
                logger.info("分类统计:")
                for category, count in sorted(category_stats.items(), key=lambda x: x[1], reverse=True):
                    label = self.classifier.get_category_label(category)
                    logger.info(f"  {label} ({category}): {count} 篇")

                try:
                    self.notifier.notify_new_articles(all_new_articles)
                    # 标记为已通知
                    article_ids = [a.id for a in all_new_articles if a.id]
                    self.db.mark_as_notified(article_ids)
                except Exception as e:
                    logger.error(f"发送通知失败: {e}")
            else:
                logger.info("没有新文章")

            elapsed = time.time() - start_time
            logger.info(f"数据收集任务完成，耗时 {elapsed:.2f} 秒")
            logger.info("=" * 60)

            return all_new_articles

        finally:
            with self.lock:
                self.is_collecting = False

    def _run_loop(self):
        """后台运行循环"""
        logger.info("定时任务调度器已启动")

        # 立即执行一次
        try:
            self.collect_all()
        except Exception as e:
            logger.error(f"首次收集失败: {e}", exc_info=True)

        # 定时执行
        while self.running:
            try:
                # 等待指定时间
                time.sleep(self.interval)

                if not self.running:
                    break

                # 执行收集任务
                self.collect_all()

            except Exception as e:
                logger.error(f"定时任务执行失败: {e}", exc_info=True)
                # 出错后等待1分钟再继续
                time.sleep(60)

        logger.info("定时任务调度器已停止")

    def start(self):
        """启动调度器"""
        if self.running:
            logger.warning("调度器已在运行中")
            return

        self.running = True
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        logger.info(f"调度器已启动，每 {self.interval} 秒执行一次")

    def stop(self, timeout: int = 30):
        """
        停止调度器

        Args:
            timeout: 等待超时时间（秒）
        """
        if not self.running:
            return

        logger.info("正在停止调度器...")
        self.running = False

        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=timeout)
            if self.thread.is_alive():
                logger.warning(f"调度器在 {timeout} 秒内未能停止")
            else:
                logger.info("调度器已停止")

    def trigger_collect(self) -> List[Article]:
        """
        手动触发收集任务

        Returns:
            新收集的文章列表
        """
        logger.info("手动触发收集任务")
        return self.collect_all()

    def get_next_run_time(self) -> Optional[datetime]:
        """
        获取下次执行时间

        Returns:
            下次执行时间，如果调度器未运行返回None
        """
        if not self.running:
            return None

        last_fetch = self.db.get_last_fetch_time()
        if last_fetch:
            from datetime import timedelta
            return last_fetch + timedelta(seconds=self.interval)
        return None


def setup_signal_handlers(scheduler: Scheduler):
    """
    设置信号处理器，实现优雅关闭

    Args:
        scheduler: 调度器实例
    """
    def signal_handler(signum, frame):
        logger.info(f"收到信号 {signum}，准备关闭...")
        scheduler.stop()

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
