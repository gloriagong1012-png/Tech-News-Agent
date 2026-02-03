#!/usr/bin/env python3
"""
数据迁移脚本：根据 source 更新现有文章的 category
"""
import sys
import os
import sqlite3
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 分类映射规则
CATEGORY_MAPPING = {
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

def migrate_categories(db_path='./data/news.db'):
    """执行分类迁移"""
    print(f"开始迁移数据库: {db_path}")
    print(f"迁移时间: {datetime.now().isoformat()}")
    print("-" * 60)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # 1. 检查 category 列是否存在
        cursor.execute("PRAGMA table_info(articles)")
        columns = [col[1] for col in cursor.fetchall()]
        if 'category' not in columns:
            print("错误: category 列不存在，请先运行数据库初始化")
            return False

        # 2. 获取当前文章统计
        cursor.execute("SELECT COUNT(*) FROM articles")
        total_articles = cursor.fetchone()[0]
        print(f"数据库中共有 {total_articles} 篇文章")

        # 3. 按数据源统计
        cursor.execute("SELECT source, COUNT(*) FROM articles GROUP BY source")
        source_stats = cursor.fetchall()
        print("\n当前数据源分布:")
        for source, count in source_stats:
            category = CATEGORY_MAPPING.get(source, 'community')
            print(f"  {source}: {count} 篇 -> {category}")

        # 4. 执行分类更新
        print("\n开始更新分类...")
        updated_counts = {}

        for source, category in CATEGORY_MAPPING.items():
            cursor.execute("""
                UPDATE articles
                SET category = ?
                WHERE source = ? AND (category IS NULL OR category = 'community')
            """, (category, source))
            updated = cursor.rowcount
            if updated > 0:
                updated_counts[source] = updated
                print(f"  ✓ {source}: 更新 {updated} 篇文章为 {category}")

        # 5. 处理未识别的数据源（设置为默认分类 community）
        cursor.execute("""
            SELECT DISTINCT source FROM articles
            WHERE source NOT IN ({})
        """.format(','.join('?' * len(CATEGORY_MAPPING))),
        list(CATEGORY_MAPPING.keys()))

        unknown_sources = cursor.fetchall()
        if unknown_sources:
            print("\n未识别的数据源（将设置为 community）:")
            for (source,) in unknown_sources:
                cursor.execute("""
                    UPDATE articles
                    SET category = 'community'
                    WHERE source = ? AND category IS NULL
                """, (source,))
                updated = cursor.rowcount
                if updated > 0:
                    print(f"  ⚠ {source}: 更新 {updated} 篇文章为 community")

        # 6. 提交事务
        conn.commit()

        # 7. 验证结果
        print("\n" + "=" * 60)
        print("迁移完成！验证结果:")
        cursor.execute("""
            SELECT category, COUNT(*)
            FROM articles
            GROUP BY category
            ORDER BY COUNT(*) DESC
        """)
        category_stats = cursor.fetchall()

        for category, count in category_stats:
            percentage = (count / total_articles * 100) if total_articles > 0 else 0
            print(f"  {category}: {count} 篇 ({percentage:.1f}%)")

        # 8. 检查是否有未分类的文章
        cursor.execute("SELECT COUNT(*) FROM articles WHERE category IS NULL")
        null_count = cursor.fetchone()[0]
        if null_count > 0:
            print(f"\n⚠ 警告: 仍有 {null_count} 篇文章未分类")
            return False
        else:
            print("\n✓ 所有文章都已正确分类")
            return True

    except Exception as e:
        print(f"\n错误: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

if __name__ == '__main__':
    success = migrate_categories()
    sys.exit(0 if success else 1)
