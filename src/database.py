"""
数据库操作模块
"""
import sqlite3
import logging
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from contextlib import contextmanager
import json

from src.models import Article, Source


logger = logging.getLogger(__name__)


class Database:
    """数据库管理类"""

    def __init__(self, db_path: str = './data/news.db'):
        self.db_path = db_path
        self.init_database()

    def init_database(self):
        """初始化数据库，创建表和索引"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 创建articles表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS articles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    url TEXT UNIQUE NOT NULL,
                    source TEXT NOT NULL,
                    published_at DATETIME,
                    fetched_at DATETIME NOT NULL,
                    content_snippet TEXT,
                    author TEXT,
                    metadata TEXT,
                    is_notified BOOLEAN DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # 创建索引
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_articles_source
                ON articles(source)
            ''')
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_articles_published_at
                ON articles(published_at)
            ''')
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_articles_fetched_at
                ON articles(fetched_at)
            ''')
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_articles_is_notified
                ON articles(is_notified)
            ''')

            # 添加category列（如果不存在）
            try:
                cursor.execute("SELECT category FROM articles LIMIT 1")
            except sqlite3.OperationalError:
                # category列不存在，添加它
                logger.info("添加category列到articles表")
                cursor.execute('''
                    ALTER TABLE articles ADD COLUMN category TEXT DEFAULT 'community'
                ''')
                # 创建category索引
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_articles_category
                    ON articles(category)
                ''')
                conn.commit()
                logger.info("category列和索引创建完成")

            # 创建sources表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sources (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    type TEXT NOT NULL,
                    url TEXT NOT NULL,
                    is_active BOOLEAN DEFAULT 1,
                    last_fetch_at DATETIME,
                    fetch_count INTEGER DEFAULT 0,
                    error_count INTEGER DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            conn.commit()
            logger.info("数据库初始化完成")

    @contextmanager
    def get_connection(self):
        """获取数据库连接（上下文管理器）"""
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
        finally:
            conn.close()

    def insert_article(self, article: Article) -> Optional[int]:
        """
        插入文章，URL去重
        返回：文章ID，如果URL已存在返回None
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO articles
                    (title, url, source, published_at, fetched_at,
                     content_snippet, author, metadata, is_notified, category)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    article.title,
                    article.url,
                    article.source,
                    article.published_at.isoformat() if article.published_at else None,
                    article.fetched_at.isoformat() if article.fetched_at else datetime.now().isoformat(),
                    article.content_snippet,
                    article.author,
                    json.dumps(article.metadata) if article.metadata else None,
                    article.is_notified,
                    article.category
                ))
                conn.commit()
                return cursor.lastrowid
        except sqlite3.IntegrityError:
            # URL已存在
            logger.debug(f"文章URL已存在，跳过: {article.url}")
            return None
        except Exception as e:
            logger.error(f"插入文章失败: {e}")
            return None

    def query_articles(
        self,
        source: Optional[str] = None,
        since: Optional[datetime] = None,
        limit: int = 50,
        offset: int = 0,
        is_notified: Optional[bool] = None,
        search: Optional[str] = None,
        category: Optional[str] = None
    ) -> List[Article]:
        """
        查询文章列表
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            query = 'SELECT * FROM articles WHERE 1=1'
            params = []

            if source:
                # 支持多个数据源，用逗号分隔
                sources = [s.strip() for s in source.split(',')]
                placeholders = ','.join('?' * len(sources))
                query += f' AND source IN ({placeholders})'
                params.extend(sources)

            if since:
                query += ' AND published_at >= ?'
                params.append(since.isoformat())

            if is_notified is not None:
                query += ' AND is_notified = ?'
                params.append(int(is_notified))

            if search:
                query += ' AND title LIKE ?'
                params.append(f'%{search}%')

            if category:
                # 支持多个分类，用逗号分隔
                categories = [c.strip() for c in category.split(',')]
                placeholders = ','.join('?' * len(categories))
                query += f' AND category IN ({placeholders})'
                params.extend(categories)

            query += ' ORDER BY published_at DESC, fetched_at DESC'
            query += ' LIMIT ? OFFSET ?'
            params.extend([limit, offset])

            cursor.execute(query, params)
            rows = cursor.fetchall()

            return [Article.from_db_row(row) for row in rows]

    def count_articles(
        self,
        source: Optional[str] = None,
        since: Optional[datetime] = None,
        is_notified: Optional[bool] = None,
        category: Optional[str] = None
    ) -> int:
        """统计文章数量"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            query = 'SELECT COUNT(*) FROM articles WHERE 1=1'
            params = []

            if source:
                # 支持多个数据源，用逗号分隔
                sources = [s.strip() for s in source.split(',')]
                placeholders = ','.join('?' * len(sources))
                query += f' AND source IN ({placeholders})'
                params.extend(sources)

            if since:
                query += ' AND published_at >= ?'
                params.append(since.isoformat())

            if is_notified is not None:
                query += ' AND is_notified = ?'
                params.append(int(is_notified))

            if category:
                # 支持多个分类，用逗号分隔
                categories = [c.strip() for c in category.split(',')]
                placeholders = ','.join('?' * len(categories))
                query += f' AND category IN ({placeholders})'
                params.extend(categories)

            cursor.execute(query, params)
            return cursor.fetchone()[0]

    def count_by_source(self) -> Dict[str, int]:
        """按数据源统计文章数量"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT source, COUNT(*) as count
                FROM articles
                GROUP BY source
            ''')
            return {row[0]: row[1] for row in cursor.fetchall()}

    def count_by_category(self) -> Dict[str, int]:
        """按分类统计文章数量"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT category, COUNT(*) as count
                FROM articles
                GROUP BY category
                ORDER BY count DESC
            ''')
            return {row[0]: row[1] for row in cursor.fetchall()}

    def get_today_count(self) -> int:
        """获取今日新增文章数"""
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        return self.count_articles(since=today)

    def mark_as_notified(self, article_ids: List[int]):
        """标记文章为已通知"""
        if not article_ids:
            return

        with self.get_connection() as conn:
            cursor = conn.cursor()
            placeholders = ','.join('?' * len(article_ids))
            cursor.execute(f'''
                UPDATE articles
                SET is_notified = 1
                WHERE id IN ({placeholders})
            ''', article_ids)
            conn.commit()
            logger.info(f"标记 {len(article_ids)} 篇文章为已通知")

    def insert_or_update_source(self, source: Source) -> int:
        """插入或更新数据源"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO sources (name, type, url, is_active)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    type = excluded.type,
                    url = excluded.url,
                    is_active = excluded.is_active
            ''', (source.name, source.type, source.url, source.is_active))
            conn.commit()
            return cursor.lastrowid

    def update_source_fetch_success(self, source_name: str):
        """更新数据源收集成功状态"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE sources
                SET last_fetch_at = ?,
                    fetch_count = fetch_count + 1
                WHERE name = ?
            ''', (datetime.now().isoformat(), source_name))
            conn.commit()

    def update_source_fetch_error(self, source_name: str):
        """更新数据源收集失败状态"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE sources
                SET last_fetch_at = ?,
                    error_count = error_count + 1
                WHERE name = ?
            ''', (datetime.now().isoformat(), source_name))
            conn.commit()

    def get_all_sources(self) -> List[Source]:
        """获取所有数据源"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM sources WHERE is_active = 1')
            rows = cursor.fetchall()
            return [Source.from_db_row(row) for row in rows]

    def get_last_fetch_time(self) -> Optional[datetime]:
        """获取最后一次收集时间"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT MAX(last_fetch_at) FROM sources
            ''')
            result = cursor.fetchone()[0]
            return datetime.fromisoformat(result) if result else None
