"""Event Handlers for Notification Service"""
import logging
from typing import Dict

from ..services.email_service import EmailService

logger = logging.getLogger(__name__)


class EventHandlers:
    """Handlers for different event types."""
    
    def __init__(self, email_service: EmailService):
        self.email_service = email_service
    
    def handle_order_created(self, event: Dict):
        """
        Handle order.created event.
        Send order confirmation email to customer.
        """
        try:
            data = event.get('data', {})
            order_id = data.get('order_id')
            order_number = data.get('order_number')
            customer_email = data.get('customer_email', 'test@example.com')
            total_amount = data.get('total_amount')
            
            logger.info(f"📧 Sending order confirmation email for order: {order_number}")
            
            # Prepare email data
            email_data = {
                'order_number': order_number,
                'total_amount': total_amount,
                'order_id': order_id
            }
            
            # Send email
            self.email_service.send_order_confirmation(
                to_email=customer_email,
                data=email_data
            )
            
            logger.info(f"✅ Order confirmation email sent: {order_number}")
            
        except Exception as e:
            logger.error(f"❌ Failed to send order confirmation email: {e}")
    
    def handle_order_shipped(self, event: Dict):
        """
        Handle order.shipped event.
        Send shipping notification email.
        """
        try:
            data = event.get('data', {})
            order_number = data.get('order_number')
            customer_email = data.get('customer_email', 'test@example.com')
            tracking_number = data.get('tracking_number', 'N/A')
            
            logger.info(f"📧 Sending shipping notification for order: {order_number}")
            
            email_data = {
                'order_number': order_number,
                'tracking_number': tracking_number
            }
            
            self.email_service.send_shipping_notification(
                to_email=customer_email,
                data=email_data
            )
            
            logger.info(f"✅ Shipping notification sent: {order_number}")
            
        except Exception as e:
            logger.error(f"❌ Failed to send shipping notification: {e}")
    
    def handle_order_delivered(self, event: Dict):
        """
        Handle order.delivered event.
        Send delivery confirmation email.
        """
        try:
            data = event.get('data', {})
            order_number = data.get('order_number')
            customer_email = data.get('customer_email', 'test@example.com')
            
            logger.info(f"📧 Sending delivery confirmation for order: {order_number}")
            
            email_data = {
                'order_number': order_number
            }
            
            self.email_service.send_delivery_confirmation(
                to_email=customer_email,
                data=email_data
            )
            
            logger.info(f"✅ Delivery confirmation sent: {order_number}")
            
        except Exception as e:
            logger.error(f"❌ Failed to send delivery confirmation: {e}")
    
    def handle_payment_completed(self, event: Dict):
        """
        Handle payment.completed event.
        Send payment confirmation email.
        """
        try:
            data = event.get('data', {})
            order_number = data.get('order_number')
            customer_email = data.get('customer_email', 'test@example.com')
            amount = data.get('amount')
            
            logger.info(f"📧 Sending payment confirmation for order: {order_number}")
            
            email_data = {
                'order_number': order_number,
                'amount': amount
            }
            
            self.email_service.send_payment_confirmation(
                to_email=customer_email,
                data=email_data
            )
            
            logger.info(f"✅ Payment confirmation sent: {order_number}")
            
        except Exception as e:
            logger.error(f"❌ Failed to send payment confirmation: {e}")

