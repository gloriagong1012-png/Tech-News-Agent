#!/usr/bin/env python3
"""
演示翻译功能的实际效果
"""
import yaml
from src.translator import Translator
from src.collectors.hackernews import HackerNewsCollector


def demo_translation():
    """演示翻译功能"""
    print("=" * 80)
    print("自动翻译功能演示")
    print("=" * 80)
    print()

    # 加载配置
    with open('config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    translator_config = config.get('translator', {})
    translator = Translator(translator_config)

    # 收集真实的Hacker News文章
    print("📡 正在从 Hacker News 收集最新文章...")
    collector = HackerNewsCollector()
    articles = collector.collect()[:5]  # 只取前5篇
    print(f"✅ 收集到 {len(articles)} 篇文章\n")

    print("=" * 80)
    print("翻译前后对比")
    print("=" * 80)
    print()

    for i, article in enumerate(articles, 1):
        print(f"【文章 {i}】")
        print(f"原标题: {article.title}")

        # 翻译
        translator.translate_article(article, "Hacker News")

        print(f"译标题: {article.title}")

        # 显示原文（从metadata中获取）
        if article.metadata and 'original_title' in article.metadata:
            print(f"✅ 原文已保存到metadata")

        print("-" * 80)
        print()

    print("=" * 80)
    print("翻译统计")
    print("=" * 80)
    print(f"总文章数: {len(articles)}")
    print(f"已翻译数: {sum(1 for a in articles if a.metadata and 'original_title' in a.metadata)}")
    print()
    print("💡 提示: 翻译后的文章会自动保存原文到metadata字段")
    print("💡 国外数据源（Hacker News、GitHub Trending、arXiv）会自动翻译")
    print("💡 国内数据源（36氪、虎嗅等）不会翻译")
    print()


if __name__ == '__main__':
    demo_translation()
