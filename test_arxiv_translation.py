#!/usr/bin/env python3
"""
测试 arXiv 翻译并保存到数据库
"""
import sys
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

from src.database import Database
from src.collectors.arxiv import ArXivCollector
from src.translator import Translator

def main():
    print("=" * 60)
    print("测试 arXiv 收集、翻译并保存到数据库")
    print("=" * 60)

    # 初始化数据库
    db = Database('./data/news.db')
    print("\n✓ 数据库初始化完成")

    # 初始化收集器
    collector = ArXivCollector()
    print(f"✓ 收集器初始化完成 (API: {collector.api_url})")

    # 收集文章
    print(f"\n开始收集 arXiv 论文...")
    articles = collector.safe_collect()
    print(f"✓ 收集完成！获取 {len(articles)} 篇论文")

    if not articles:
        print("✗ 没有收集到文章")
        return

    # 初始化翻译器
    translator_config = {
        'enabled': True,
        'engine': 'bing',
        'target_sources': ['arXiv'],
        'retry_count': 2,
        'retry_delay': 1
    }
    translator = Translator(translator_config)
    print(f"\n✓ 翻译器初始化完成")

    # 翻译文章
    print(f"\n开始翻译...")
    articles = translator.translate_articles(articles, 'arXiv')
    print(f"✓ 翻译完成")

    # 显示前3篇翻译结果
    print("\n" + "=" * 60)
    print("翻译结果示例（前3篇）")
    print("=" * 60)
    for i, article in enumerate(articles[:3], 1):
        print(f"\n{i}. 译标题: {article.title[:80]}")
        if article.metadata and 'original_title' in article.metadata:
            print(f"   原标题: {article.metadata['original_title'][:80]}")
        print(f"   URL: {article.url}")
        print(f"   译摘要: {article.content_snippet[:100]}...")

    # 保存到数据库
    print("\n" + "=" * 60)
    print("保存到数据库")
    print("=" * 60)

    new_count = 0
    for article in articles:
        article_id = db.insert_article(article)
        if article_id:
            new_count += 1

    print(f"\n✓ 成功保存 {new_count}/{len(articles)} 篇文章到数据库")

    # 验证数据库中的数据
    print("\n" + "=" * 60)
    print("验证数据库中的翻译数据")
    print("=" * 60)

    import sqlite3
    conn = sqlite3.connect('./data/news.db')
    cursor = conn.cursor()
    cursor.execute("SELECT title, metadata FROM articles WHERE source='arXiv' ORDER BY id DESC LIMIT 3")
    rows = cursor.fetchall()

    print(f"\n数据库中最新的 {len(rows)} 篇 arXiv 文章:")
    for i, (title, metadata) in enumerate(rows, 1):
        print(f"\n{i}. 标题: {title[:80]}")
        if 'original_title' in metadata:
            print(f"   ✓ 包含原文（已翻译）")
        else:
            print(f"   ✗ 未翻译")

    conn.close()

    print("\n" + "=" * 60)
    print("✓ 测试完成！")
    print("=" * 60)

if __name__ == '__main__':
    main()
