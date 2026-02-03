"""
Flask Web应用
"""
from flask import Flask, render_template, jsonify, request
from datetime import datetime, timedelta
import logging
from typing import Optional

from src.database import Database
from src.scheduler import Scheduler


logger = logging.getLogger(__name__)


def create_app(db: Database, scheduler: Optional[Scheduler] = None) -> Flask:
    """
    创建Flask应用

    Args:
        db: 数据库实例
        scheduler: 调度器实例（可选）

    Returns:
        Flask应用实例
    """
    app = Flask(__name__)

    # 存储全局对象
    app.db = db
    app.scheduler = scheduler

    @app.route('/')
    def index():
        """主页"""
        return render_template('index.html')

    @app.route('/api/articles')
    def get_articles():
        """
        获取文章列表API

        Query参数:
            source: 数据源名称（可选）
            category: 分类（可选，支持逗号分隔多个分类）
            since: 时间范围（24h, today, yesterday, 7d, all）
            limit: 返回数量限制（默认20）
            offset: 偏移量（默认0）
            search: 搜索关键词（可选）
        """
        try:
            # 获取查询参数
            source = request.args.get('source', None)
            category = request.args.get('category', None)
            since_param = request.args.get('since', '24h')
            limit = request.args.get('limit', 20, type=int)
            offset = request.args.get('offset', 0, type=int)
            search = request.args.get('search', None)

            # 解析时间范围
            since = parse_time_range(since_param)

            # 查询文章
            articles = db.query_articles(
                source=source if source else None,
                category=category if category else None,
                since=since,
                limit=limit,
                offset=offset,
                search=search if search else None
            )

            # 统计总数
            total = db.count_articles(
                source=source if source else None,
                category=category if category else None,
                since=since
            )

            return jsonify({
                'articles': [article.to_dict() for article in articles],
                'total': total,
                'limit': limit,
                'offset': offset
            })

        except Exception as e:
            logger.error(f"获取文章列表失败: {e}", exc_info=True)
            return jsonify({'error': str(e)}), 500

    @app.route('/api/sources')
    def get_sources():
        """获取数据源列表API"""
        try:
            sources = db.get_all_sources()
            source_counts = db.count_by_source()

            sources_data = []
            for source in sources:
                source_dict = source.to_dict()
                source_dict['count'] = source_counts.get(source.name, 0)
                sources_data.append(source_dict)

            return jsonify({
                'sources': sources_data
            })

        except Exception as e:
            logger.error(f"获取数据源列表失败: {e}", exc_info=True)
            return jsonify({'error': str(e)}), 500

    @app.route('/api/stats')
    def get_stats():
        """获取统计信息API"""
        try:
            total = db.count_articles()
            today = db.get_today_count()
            by_source = db.count_by_source()
            by_category = db.count_by_category()
            last_update = db.get_last_fetch_time()

            # 计算下次更新时间
            next_update = None
            if scheduler and last_update:
                next_update_time = scheduler.get_next_run_time()
                if next_update_time:
                    next_update = next_update_time.isoformat()

            return jsonify({
                'total': total,
                'today': today,
                'by_source': by_source,
                'by_category': by_category,
                'last_update': last_update.isoformat() if last_update else None,
                'next_update': next_update
            })

        except Exception as e:
            logger.error(f"获取统计信息失败: {e}", exc_info=True)
            return jsonify({'error': str(e)}), 500

    @app.route('/api/refresh', methods=['POST'])
    def trigger_refresh():
        """手动触发收集API"""
        try:
            if not scheduler:
                return jsonify({'error': '调度器未初始化'}), 500

            # 检查是否正在收集
            if scheduler.is_collecting:
                return jsonify({
                    'status': 'collecting',
                    'message': '正在收集中，请稍后再试'
                }), 409

            # 在后台线程触发收集
            import threading
            def collect_task():
                try:
                    scheduler.trigger_collect()
                except Exception as e:
                    logger.error(f"手动收集失败: {e}", exc_info=True)

            thread = threading.Thread(target=collect_task, daemon=True)
            thread.start()

            return jsonify({
                'status': 'triggered',
                'message': '收集任务已触发'
            })

        except Exception as e:
            logger.error(f"触发收集失败: {e}", exc_info=True)
            return jsonify({'error': str(e)}), 500

    @app.errorhandler(404)
    def not_found(error):
        """404错误处理"""
        return jsonify({'error': 'Not found'}), 404

    @app.errorhandler(500)
    def internal_error(error):
        """500错误处理"""
        logger.error(f"Internal error: {error}", exc_info=True)
        return jsonify({'error': 'Internal server error'}), 500

    return app


def parse_time_range(since_param: str) -> Optional[datetime]:
    """
    解析时间范围参数

    Args:
        since_param: 时间范围字符串（24h, today, yesterday, 7d, all）

    Returns:
        起始时间，如果是all返回None
    """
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
        # 默认24小时
        return now - timedelta(hours=24)
