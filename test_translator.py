#!/usr/bin/env python3
"""
测试翻译功能
"""
import yaml
from src.translator import Translator
from src.models import Article
from datetime import datetime


def test_translator():
    """测试翻译器"""
    # 加载配置
    with open('config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    translator_config = config.get('translator', {})
    translator = Translator(translator_config)

    print("=" * 70)
    print("翻译功能测试")
    print("=" * 70)
    print()

    # 测试文章
    test_articles = [
        Article(
            title="Ask HN: Where do all the web devs talk?",
            url="https://news.ycombinator.com/item?id=123",
            source="Hacker News",
            published_at=datetime.now(),
            fetched_at=datetime.now(),
            content_snippet="I'm looking for communities where web developers discuss modern frameworks and best practices."
        ),
        Article(
            title="The Physics of Ideas: Reality as a Coordination Problem",
            url="https://example.com/physics",
            source="Hacker News",
            published_at=datetime.now(),
            fetched_at=datetime.now(),
            content_snippet="This article explores how ideas spread through society and the physics behind coordination."
        ),
        Article(
            title="Attention Is All You Need - Transformer Architecture Explained",
            url="https://arxiv.org/abs/123",
            source="arXiv",
            published_at=datetime.now(),
            fetched_at=datetime.now(),
            content_snippet="We propose a new simple network architecture, the Transformer, based solely on attention mechanisms."
        ),
    ]

    print("测试单篇文章翻译:")
    print("-" * 70)
    for i, article in enumerate(test_articles, 1):
        print(f"\n{i}. 原标题: {article.title}")
        print(f"   原内容: {article.content_snippet[:80]}...")

        # 翻译
        translator.translate_article(article, article.source)

        print(f"   ✅ 译标题: {article.title}")
        if article.content_snippet:
            print(f"   ✅ 译内容: {article.content_snippet[:80]}...")

        # 检查是否保存了原文
        if article.metadata:
            print(f"   📝 原文已保存到metadata")

    print("\n" + "=" * 70)
    print("批量翻译测试")
    print("=" * 70)

    # 创建新的测试文章
    batch_articles = [
        Article(
            title="GitHub Copilot now supports multiple programming languages",
            url="https://github.com/1",
            source="GitHub Trending",
            published_at=datetime.now(),
            fetched_at=datetime.now()
        ),
        Article(
            title="New AI model achieves state-of-the-art results on ImageNet",
            url="https://arxiv.org/2",
            source="arXiv",
            published_at=datetime.now(),
            fetched_at=datetime.now()
        ),
    ]

    print(f"\n翻译前: {len(batch_articles)} 篇文章")
    translated = translator.translate_articles(batch_articles, "GitHub Trending")
    print(f"翻译后: {len(translated)} 篇文章\n")

    for article in translated:
        print(f"  - {article.title}")

    print("\n" + "=" * 70)
    print("测试完成！")
    print("=" * 70)


if __name__ == '__main__':
    test_translator()
