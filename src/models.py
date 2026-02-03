"""
数据模型定义
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Dict, Any
import json


@dataclass
class Article:
    """文章数据模型"""
    id: Optional[int] = None
    title: str = ""
    url: str = ""
    source: str = ""
    published_at: Optional[datetime] = None
    fetched_at: Optional[datetime] = None
    content_snippet: Optional[str] = None
    author: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    is_notified: bool = False
    created_at: Optional[datetime] = None
    category: str = "community"  # 文章分类：official-media, community, academic, open-source

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'id': self.id,
            'title': self.title,
            'url': self.url,
            'source': self.source,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'fetched_at': self.fetched_at.isoformat() if self.fetched_at else None,
            'content_snippet': self.content_snippet,
            'author': self.author,
            'metadata': self.metadata,
            'is_notified': self.is_notified,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'category': self.category,
        }

    @classmethod
    def from_db_row(cls, row: tuple) -> 'Article':
        """从数据库行创建对象"""
        return cls(
            id=row[0],
            title=row[1],
            url=row[2],
            source=row[3],
            published_at=datetime.fromisoformat(row[4]) if row[4] else None,
            fetched_at=datetime.fromisoformat(row[5]) if row[5] else None,
            content_snippet=row[6],
            author=row[7],
            metadata=json.loads(row[8]) if row[8] else None,
            is_notified=bool(row[9]),
            created_at=datetime.fromisoformat(row[10]) if row[10] else None,
            category=row[11] if len(row) > 11 and row[11] else "community",
        )


@dataclass
class Source:
    """数据源模型"""
    id: Optional[int] = None
    name: str = ""
    type: str = ""  # api, rss, scraper
    url: str = ""
    is_active: bool = True
    last_fetch_at: Optional[datetime] = None
    fetch_count: int = 0
    error_count: int = 0
    created_at: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'url': self.url,
            'is_active': self.is_active,
            'last_fetch_at': self.last_fetch_at.isoformat() if self.last_fetch_at else None,
            'fetch_count': self.fetch_count,
            'error_count': self.error_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def from_db_row(cls, row: tuple) -> 'Source':
        """从数据库行创建对象"""
        return cls(
            id=row[0],
            name=row[1],
            type=row[2],
            url=row[3],
            is_active=bool(row[4]),
            last_fetch_at=datetime.fromisoformat(row[5]) if row[5] else None,
            fetch_count=row[6],
            error_count=row[7],
            created_at=datetime.fromisoformat(row[8]) if row[8] else None,
        )
