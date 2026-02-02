"""
通知服务模块
"""
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Any
from datetime import datetime
from collections import defaultdict

from src.models import Article

try:
    import pync
    PYNC_AVAILABLE = True
except ImportError:
    PYNC_AVAILABLE = False
    logging.warning("pync未安装，桌面通知功能不可用")


logger = logging.getLogger(__name__)


class Notifier:
    """通知服务类"""

    def __init__(self, config: Dict[str, Any]):
        """
        初始化通知服务

        Args:
            config: 通知配置字典
        """
        self.config = config
        self.desktop_enabled = config.get('desktop', {}).get('enabled', True)
        self.email_enabled = config.get('email', {}).get('enabled', False)
        self.email_config = config.get('email', {})

    def send_desktop_notification(self, title: str, message: str = "") -> bool:
        """
        发送macOS桌面通知

        Args:
            title: 通知标题
            message: 通知内容

        Returns:
            是否发送成功
        """
        if not self.desktop_enabled:
            logger.debug("桌面通知已禁用")
            return False

        if not PYNC_AVAILABLE:
            logger.warning("pync不可用，无法发送桌面通知")
            return False

        try:
            pync.notify(message or title, title="科技资讯监控助手")
            logger.info(f"桌面通知发送成功: {title}")
            return True
        except Exception as e:
            logger.error(f"桌面通知发送失败: {e}")
            return False

    def send_email_notification(self, subject: str, body: str) -> bool:
        """
        发送邮件通知

        Args:
            subject: 邮件主题
            body: 邮件正文（HTML格式）

        Returns:
            是否发送成功
        """
        if not self.email_enabled:
            logger.debug("邮件通知已禁用")
            return False

        try:
            # 创建邮件
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.email_config.get('sender')
            msg['To'] = self.email_config.get('receiver')

            # 添加HTML正文
            html_part = MIMEText(body, 'html', 'utf-8')
            msg.attach(html_part)

            # 发送邮件
            smtp_server = self.email_config.get('smtp_server')
            smtp_port = self.email_config.get('smtp_port', 587)
            use_tls = self.email_config.get('use_tls', True)
            sender = self.email_config.get('sender')
            password = self.email_config.get('password')
            receiver = self.email_config.get('receiver')

            with smtplib.SMTP(smtp_server, smtp_port, timeout=30) as server:
                if use_tls:
                    server.starttls()
                server.login(sender, password)
                server.send_message(msg)

            logger.info(f"邮件通知发送成功: {subject}")
            return True

        except Exception as e:
            logger.error(f"邮件通知发送失败: {e}")
            return False

    def generate_email_body(self, articles: List[Article]) -> str:
        """
        生成邮件正文（按数据源分组）

        Args:
            articles: 文章列表

        Returns:
            HTML格式的邮件正文
        """
        # 按数据源分组
        grouped = defaultdict(list)
        for article in articles:
            grouped[article.source].append(article)

        # 生成HTML
        html = """
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; line-height: 1.6; }
                h2 { color: #1a73e8; border-bottom: 2px solid #1a73e8; padding-bottom: 5px; }
                h3 { color: #333; margin-top: 20px; }
                .article { margin: 10px 0; padding: 10px; background: #f5f5f5; border-radius: 5px; }
                .article-title { font-weight: bold; color: #333; }
                .article-link { color: #1a73e8; text-decoration: none; }
                .article-meta { color: #666; font-size: 0.9em; margin-top: 5px; }
                .source-count { color: #666; font-size: 0.9em; }
            </style>
        </head>
        <body>
            <h2>科技资讯摘要</h2>
        """

        for source, source_articles in sorted(grouped.items()):
            html += f'<h3>📰 {source} <span class="source-count">({len(source_articles)}条)</span></h3>'

            for article in source_articles:
                html += '<div class="article">'
                html += f'<div class="article-title">{article.title}</div>'
                html += f'<div><a class="article-link" href="{article.url}">{article.url}</a></div>'

                if article.content_snippet:
                    html += f'<div class="article-meta">{article.content_snippet}</div>'

                html += '</div>'

        html += """
        </body>
        </html>
        """

        return html

    def notify_new_articles(self, articles: List[Article]) -> bool:
        """
        通知新文章

        Args:
            articles: 新文章列表

        Returns:
            是否至少有一个通知发送成功
        """
        if not articles:
            logger.debug("没有新文章，跳过通知")
            return False

        success = False

        # 桌面通知
        if self.desktop_enabled:
            title = f"发现 {len(articles)} 条新科技资讯"
            if self.send_desktop_notification(title):
                success = True

        # 邮件通知
        if self.email_enabled:
            now = datetime.now()
            subject = f"[科技资讯] {now.strftime('%Y-%m-%d %H:%M')} - {len(articles)}条新消息"
            body = self.generate_email_body(articles)
            if self.send_email_notification(subject, body):
                success = True

        return success

    def test_notifications(self) -> Dict[str, bool]:
        """
        测试通知功能

        Returns:
            各通知渠道的测试结果
        """
        results = {}

        # 测试桌面通知
        if self.desktop_enabled:
            results['desktop'] = self.send_desktop_notification(
                "测试通知",
                "这是一条测试桌面通知"
            )
        else:
            results['desktop'] = None

        # 测试邮件通知
        if self.email_enabled:
            test_body = """
            <html>
            <body>
                <h2>测试邮件通知</h2>
                <p>这是一封测试邮件，用于验证邮件通知功能是否正常工作。</p>
                <p>如果您收到这封邮件，说明邮件通知配置正确。</p>
            </body>
            </html>
            """
            results['email'] = self.send_email_notification(
                "[测试] 科技资讯监控助手",
                test_body
            )
        else:
            results['email'] = None

        return results
