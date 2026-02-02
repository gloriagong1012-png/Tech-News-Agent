#!/usr/bin/env python3
"""
命令行工具
"""
import click
import yaml
from datetime import datetime, timedelta
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from src.database import Database
from src.notifier import Notifier


console = Console()


def load_config():
    """加载配置"""
    with open('config.yaml', 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


@click.group()
def cli():
    """科技资讯监控助手 - 命令行工具"""
    pass


@cli.command()
@click.option('--source', default=None, help='数据源名称')
@click.option('--limit', default=20, help='显示数量')
@click.option('--since', default='24h', help='时间范围 (24h, today, yesterday, 7d, all)')
def list(source, limit, since):
    """查看文章列表"""
    config = load_config()
    db = Database(config['database']['path'])

    # 解析时间范围
    since_time = parse_time_range(since)

    # 查询文章
    articles = db.query_articles(source=source, since=since_time, limit=limit)

    if not articles:
        console.print("[yellow]暂无数据[/yellow]")
        return

    # 显示标题
    title = f"最新科技资讯 (共 {len(articles)} 条)"
    if source:
        title += f" - {source}"
    console.print(Panel.fit(title, border_style="cyan"))

    # 按数据源分组
    from collections import defaultdict
    grouped = defaultdict(list)
    for article in articles:
        grouped[article.source].append(article)

    # 显示每个数据源的文章
    for source_name, items in sorted(grouped.items()):
        console.print(f"\n[bold yellow]📰 {source_name}[/bold yellow] ({len(items)}条)")
        console.print("─" * 60)

        for article in items:
            time_str = format_time_ago(article.published_at or article.fetched_at)
            console.print(f"  [dim]{time_str}[/dim] {article.title}")
            console.print(f"  [link]{article.url}[/link]")

            if article.metadata:
                meta_parts = []
                if article.metadata.get('points'):
                    meta_parts.append(f"👍 {article.metadata['points']}")
                if article.metadata.get('comments'):
                    meta_parts.append(f"💬 {article.metadata['comments']}")
                if article.metadata.get('stars_today'):
                    meta_parts.append(f"⭐ {article.metadata['stars_today']}")
                if meta_parts:
                    console.print(f"  [dim]{' | '.join(meta_parts)}[/dim]")

            console.print()


@cli.command()
def stats():
    """查看统计信息"""
    config = load_config()
    db = Database(config['database']['path'])

    total = db.count_articles()
    today = db.get_today_count()
    by_source = db.count_by_source()
    last_update = db.get_last_fetch_time()

    # 创建统计表格
    table = Table(title="统计信息", show_header=True, header_style="bold cyan")
    table.add_column("指标", style="cyan")
    table.add_column("数值", justify="right", style="green")

    table.add_row("总文章数", str(total))
    table.add_row("今日新增", str(today))
    if last_update:
        table.add_row("最后更新", format_time_ago(last_update))

    console.print(table)

    # 按数据源统计
    if by_source:
        console.print("\n[bold cyan]各数据源文章数：[/bold cyan]")
        source_table = Table(show_header=True, header_style="bold yellow")
        source_table.add_column("数据源", style="yellow")
        source_table.add_column("文章数", justify="right", style="green")

        for source_name, count in sorted(by_source.items(), key=lambda x: x[1], reverse=True):
            source_table.add_row(source_name, str(count))

        console.print(source_table)


@cli.command()
def test_notification():
    """测试通知功能"""
    config = load_config()
    notifier = Notifier(config['notification'])

    console.print("[cyan]正在测试通知功能...[/cyan]\n")

    results = notifier.test_notifications()

    # 显示结果
    table = Table(title="测试结果", show_header=True, header_style="bold cyan")
    table.add_column("通知类型", style="cyan")
    table.add_column("状态", style="green")

    for notify_type, result in results.items():
        if result is None:
            status = "[dim]未启用[/dim]"
        elif result:
            status = "[green]✓ 成功[/green]"
        else:
            status = "[red]✗ 失败[/red]"

        table.add_row(notify_type, status)

    console.print(table)


def parse_time_range(since_param: str):
    """解析时间范围"""
    now = datetime.now()

    if since_param == '24h':
        return now - timedelta(hours=24)
    elif since_param == 'today':
        return now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif since_param == 'yesterday':
        yesterday = now - timedelta(days=1)
        return yesterday.replace(hour=0, minute=0, second=0, microsecond=0)
    elif since_param == '7d':
        return now - timedelta(days=7)
    elif since_param == 'all':
        return None
    else:
        return now - timedelta(hours=24)


def format_time_ago(dt):
    """格式化时间为"X分钟前"格式"""
    if not dt:
        return '-'

    now = datetime.now()
    if dt.tzinfo:
        dt = dt.replace(tzinfo=None)

    diff = now - dt

    if diff.total_seconds() < 60:
        return '刚刚'
    elif diff.total_seconds() < 3600:
        return f'{int(diff.total_seconds() / 60)}分钟前'
    elif diff.total_seconds() < 86400:
        return f'{int(diff.total_seconds() / 3600)}小时前'
    elif diff.total_seconds() < 604800:
        return f'{int(diff.total_seconds() / 86400)}天前'
    else:
        return dt.strftime('%Y-%m-%d')


if __name__ == '__main__':
    cli()
