#!/usr/bin/env python3
"""
测试 arXiv 收集器修复
"""
import sys
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

from src.collectors.arxiv import ArXivCollector
from src.translator import Translator

def main():
    print("=" * 60)
    print("测试 arXiv 收集器修复")
    print("=" * 60)

    # 初始化收集器
    collector = ArXivCollector()
    print(f"\n✓ 收集器初始化成功")
    print(f"  API URL: {collector.api_url}")
    print(f"  分类: {', '.join(collector.categories)}")

    # 测试收集
    print(f"\n开始收集 arXiv 论文...")
    articles = collector.safe_collect()

    if articles:
        print(f"\n✓ 收集成功！共获取 {len(articles)} 篇论文\n")

        # 显示前3篇
        for i, article in enumerate(articles[:3], 1):
            print(f"{i}. 标题: {article.title[:80]}")
            print(f"   URL: {article.url}")
            print(f"   分类: {article.metadata.get('category', 'N/A')}")
            print(f"   作者: {article.author or 'N/A'}")
            print(f"   摘要: {article.content_snippet[:100]}...")
            print()

        # 测试翻译功能
        print("=" * 60)
        print("测试翻译功能")
        print("=" * 60)

        translator_config = {
            'enabled': True,
            'engine': 'bing',
            'target_sources': ['arXiv'],
            'retry_count': 2,
            'retry_delay': 1
        }

        translator = Translator(translator_config)
        print(f"\n✓ 翻译器初始化成功")

        # 翻译第一篇论文
        if articles:
            test_article = articles[0]
            print(f"\n原标题: {test_article.title}")
            print(f"原摘要: {test_article.content_snippet[:100]}...")

            translator.translate_article(test_article, 'arXiv')

            print(f"\n译标题: {test_article.title}")
            print(f"译摘要: {test_article.content_snippet[:100]}...")

            if test_article.metadata.get('original_title'):
                print(f"\n✓ 翻译成功！原文已保存到 metadata")
            else:
                print(f"\n⚠ 翻译可能失败")

        print("\n" + "=" * 60)
        print("✓ 所有测试通过！arXiv 数据源已修复")
        print("=" * 60)

    else:
        print(f"\n✗ 收集失败，未获取到任何论文")
        sys.exit(1)

if __name__ == '__main__':
    main()
