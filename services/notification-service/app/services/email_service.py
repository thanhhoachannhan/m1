"""Email Service with SMTP"""
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from typing import Dict

logger = logging.getLogger(__name__)


class EmailService:
    """
    Email service for sending notifications.
    Uses SMTP for production, mock for testing.
    """
    
    def __init__(
        self,
        smtp_host: str = "smtp.gmail.com",
        smtp_port: int = 587,
        smtp_user: str = "",
        smtp_password: str = "",
        from_email: str = "noreply@ecommerce.com",
        mock_mode: bool = True
    ):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.smtp_user = smtp_user
        self.smtp_password = smtp_password
        self.from_email = from_email
        self.mock_mode = mock_mode
        
        # Setup Jinja2 for templates
        template_dir = Path(__file__).parent.parent / "templates"
        self.jinja_env = Environment(loader=FileSystemLoader(str(template_dir)))
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str
    ):
        """Send email via SMTP."""
        if self.mock_mode:
            logger.info(f"📧 [MOCK] Email sent to: {to_email}")
            logger.info(f"   Subject: {subject}")
            logger.info(f"   Content length: {len(html_content)} chars")
            return
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.from_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Attach HTML content
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Send via SMTP
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                if self.smtp_user and self.smtp_password:
                    server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"✅ Email sent to: {to_email}")
            
        except Exception as e:
            logger.error(f"❌ Failed to send email: {e}")
            raise
    
    def send_order_confirmation(self, to_email: str, data: Dict):
        """Send order confirmation email."""
        template = self.jinja_env.get_template('order_confirmation.html')
        html_content = template.render(**data)
        
        subject = f"Xác nhận đơn hàng #{data['order_number']}"
        self.send_email(to_email, subject, html_content)
    
    def send_shipping_notification(self, to_email: str, data: Dict):
        """Send shipping notification email."""
        template = self.jinja_env.get_template('order_shipped.html')
        html_content = template.render(**data)
        
        subject = f"Đơn hàng #{data['order_number']} đang được giao"
        self.send_email(to_email, subject, html_content)
    
    def send_delivery_confirmation(self, to_email: str, data: Dict):
        """Send delivery confirmation email."""
        template = self.jinja_env.get_template('order_delivered.html')
        html_content = template.render(**data)
        
        subject = f"Đơn hàng #{data['order_number']} đã giao thành công"
        self.send_email(to_email, subject, html_content)
    
    def send_payment_confirmation(self, to_email: str, data: Dict):
        """Send payment confirmation email."""
        template = self.jinja_env.get_template('payment_confirmation.html')
        html_content = template.render(**data)
        
        subject = f"Thanh toán thành công - Đơn hàng #{data['order_number']}"
        self.send_email(to_email, subject, html_content)

