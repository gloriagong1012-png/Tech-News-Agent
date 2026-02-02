#!/usr/bin/env python3
"""
简单测试 - 直接测试 requests
"""
import requests
import time

print("测试1: 获取 Hacker News top stories...")
try:
    start = time.time()
    response = requests.get(
        "https://hacker-news.firebaseio.com/v0/topstories.json",
        timeout=10
    )
    elapsed = time.time() - start
    print(f"  ✓ 成功! 耗时: {elapsed:.2f}秒")
    print(f"  状态码: {response.status_code}")
    story_ids = response.json()[:5]
    print(f"  获取到 {len(story_ids)} 个故事ID: {story_ids}")
except Exception as e:
    print(f"  ✗ 失败: {e}")

print("\n测试2: 获取单个故事详情...")
try:
    start = time.time()
    response = requests.get(
        "https://hacker-news.firebaseio.com/v0/item/46849567.json",
        timeout=5
    )
    elapsed = time.time() - start
    print(f"  ✓ 成功! 耗时: {elapsed:.2f}秒")
    item = response.json()
    print(f"  标题: {item.get('title', 'N/A')[:60]}")
except Exception as e:
    print(f"  ✗ 失败: {e}")

print("\n测试完成!")
