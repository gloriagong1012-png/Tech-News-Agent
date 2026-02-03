#!/usr/bin/env python3
"""
科技资讯监控助手 - 主程序入口
"""
import os
import sys
import yaml
import logging
from logging.handlers import RotatingFileHandler

from src.database import Database
from src.notifier import Notifier
from src.scheduler import Scheduler, setup_signal_handlers
from web.app import create_app


def setup_logging(config: dict):
    """
    配置日志系统

    Args:
        config: 日志配置
    """
    log_level = config.get('level', 'INFO')
    log_file = config.get('file', './logs/app.log')
    max_size = config.get('max_size', 10485760)  # 10MB
    backup_count = config.get('backup_count', 5)

    # 确保日志目录存在
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)

    # 配置根日志记录器
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level))

    # 文件处理器（带轮转）
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=max_size,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # 控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)


def load_config(config_path: str = 'config.yaml') -> dict:
    """
    加载配置文件

    Args:
        config_path: 配置文件路径

    Returns:
        配置字典
    """
    if not os.path.exists(config_path):
        print(f"错误: 配置文件 {config_path} 不存在")
        sys.exit(1)

    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    return config


def main():
    """主函数"""
    # 加载配置
    config = load_config()

    # 配置日志
    setup_logging(config.get('logging', {}))
    logger = logging.getLogger(__name__)

    logger.info("=" * 60)
    logger.info("科技资讯监控助手启动中...")
    logger.info("=" * 60)

    try:
        # 初始化数据库
        db_path = config.get('database', {}).get('path', './data/news.db')
        db_dir = os.path.dirname(db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)

        db = Database(db_path)
        logger.info(f"数据库初始化完成: {db_path}")

        # 初始化通知服务
        notifier = Notifier(config.get('notification', {}))
        logger.info("通知服务初始化完成")

        # 初始化调度器
        interval = config.get('schedule', {}).get('interval', 3600)
        filter_config = config.get('content_filter', {})
        translator_config = config.get('translator', {})
        scheduler = Scheduler(db, notifier, interval, filter_config, translator_config)
        logger.info(f"调度器初始化完成，执行间隔: {interval}秒")

        # 设置信号处理器（优雅关闭）
        setup_signal_handlers(scheduler)

        # 启动调度器
        scheduler.start()

        # 创建Flask应用
        app = create_app(db, scheduler)
        web_config = config.get('web', {})
        host = web_config.get('host', '0.0.0.0')
        port = web_config.get('port', 8080)
        debug = web_config.get('debug', False)

        logger.info("=" * 60)
        logger.info("科技资讯监控助手已启动")
        logger.info(f"Web界面: http://localhost:{port}")
        if host == '0.0.0.0':
            logger.info(f"局域网访问: http://<你的IP>:{port}")
        logger.info("按 Ctrl+C 停止程序")
        logger.info("=" * 60)

        # 启动Flask Web服务（主线程）
        app.run(host=host, port=port, debug=debug, use_reloader=False)

    except KeyboardInterrupt:
        logger.info("\n收到中断信号，正在关闭...")
    except Exception as e:
        logger.error(f"程序运行出错: {e}", exc_info=True)
        sys.exit(1)
    finally:
        logger.info("程序已退出")


if __name__ == '__main__':
    main()
