#!/usr/bin/env python3
"""
测试数据收集器
"""
import sys
import os

# 确保可以导入src模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("开始测试...")

try:
    print("1. 导入模块...")
    from src.collectors.hackernews import HackerNewsCollector
    print("   ✓ 模块导入成功")

    print("\n2. 创建收集器...")
    collector = HackerNewsCollector()
    print("   ✓ 收集器创建成功")

    print("\n3. 开始收集数据...")
    articles = collector.collect()
    print(f"   ✓ 成功收集 {len(articles)} 篇文章")

    if articles:
        print(f"\n4. 示例文章:")
        for i, article in enumerate(articles[:3], 1):
            print(f"   {i}. {article.title[:60]}")
            print(f"      URL: {article.url[:80]}")
    else:
        print("\n   警告: 没有收集到文章")

except Exception as e:
    print(f"\n✗ 测试失败: {e}")
    import traceback
    traceback.print_exc()

