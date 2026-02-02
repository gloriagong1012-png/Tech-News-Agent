#!/usr/bin/env python3
"""
调试测试
"""
import sys
import os
import logging

# 配置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# 确保可以导入src模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("开始调试测试...")
print("=" * 60)

try:
    print("\n1. 导入模块...")
    from src.collectors.hackernews import HackerNewsCollector
    print("   ✓ 模块导入成功")

    print("\n2. 创建收集器...")
    collector = HackerNewsCollector()
    print(f"   ✓ 收集器创建成功: {collector.name}")

    print("\n3. 开始收集数据...")
    print("   (这可能需要一些时间...)")
    articles = collector.collect()
    print(f"\n   ✓ 成功收集 {len(articles)} 篇文章")

    if articles:
        print(f"\n4. 前3篇文章:")
        for i, article in enumerate(articles[:3], 1):
            print(f"\n   [{i}] {article.title}")
            print(f"       URL: {article.url}")
            print(f"       来源: {article.source}")
            print(f"       作者: {article.author}")
    else:
        print("\n   ⚠ 警告: 没有收集到文章")

    print("\n" + "=" * 60)
    print("测试完成!")
    print("=" * 60)

except Exception as e:
    print(f"\n✗ 测试失败: {e}")
    import traceback
    traceback.print_exc()
