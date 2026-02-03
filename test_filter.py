#!/usr/bin/env python3
"""
测试内容过滤器
"""
import yaml
from src.filter import ContentFilter
from src.models import Article
from datetime import datetime


def test_filter():
    """测试过滤器效果"""
    # 加载配置
    with open('config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    filter_config = config.get('content_filter', {})
    content_filter = ContentFilter(filter_config)

    # 测试文章
    test_articles = [
        # 应该被过滤的文章
        Article(
            title="沪指涨1%",  # 太短
            url="https://example.com/1",
            source="测试",
            published_at=datetime.now(),
            fetched_at=datetime.now()
        ),
        Article(
            title="某公司股价大涨，市值突破千亿",  # 黑名单关键词
            url="https://example.com/2",
            source="测试",
            published_at=datetime.now(),
            fetched_at=datetime.now()
        ),
        Article(
            title="明星八卦：某某某恋情曝光",  # 黑名单关键词
            url="https://example.com/3",
            source="测试",
            published_at=datetime.now(),
            fetched_at=datetime.now()
        ),

        # 应该被保留的文章
        Article(
            title="深度学习框架PyTorch发布新版本，性能提升50%",  # 白名单关键词
            url="https://example.com/4",
            source="测试",
            published_at=datetime.now(),
            fetched_at=datetime.now(),
            content_snippet="PyTorch团队宣布发布最新版本，引入了多项性能优化..."
        ),
        Article(
            title="开源项目Kubernetes迎来重大更新，支持AI工作负载",  # 白名单关键词
            url="https://example.com/5",
            source="测试",
            published_at=datetime.now(),
            fetched_at=datetime.now(),
            content_snippet="Kubernetes社区发布了最新版本，新增了对AI/ML工作负载的原生支持..."
        ),
        Article(
            title="GitHub推出AI代码助手，开发者效率提升3倍",  # 白名单关键词
            url="https://example.com/6",
            source="测试",
            published_at=datetime.now(),
            fetched_at=datetime.now(),
            content_snippet="GitHub发布了基于GPT-4的代码助手工具..."
        ),
    ]

    print("=" * 70)
    print("内容过滤器测试")
    print("=" * 70)
    print()

    for i, article in enumerate(test_articles, 1):
        result = content_filter.filter_article(article)
        score = content_filter.get_article_score(article)
        status = "✅ 保留" if result else "❌ 过滤"

        print(f"{i}. {status} (评分: {score})")
        print(f"   标题: {article.title}")
        print(f"   长度: {len(article.title)}字")
        print()

    # 批量过滤测试
    print("=" * 70)
    print("批量过滤测试")
    print("=" * 70)
    filtered = content_filter.filter_articles(test_articles)
    print(f"原始文章数: {len(test_articles)}")
    print(f"过滤后数量: {len(filtered)}")
    print(f"过滤掉数量: {len(test_articles) - len(filtered)}")
    print()

    print("保留的文章:")
    for article in filtered:
        print(f"  - {article.title}")


if __name__ == '__main__':
    test_filter()
