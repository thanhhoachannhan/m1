"""Notification Service - Main Application"""
import logging
import sys

from .events.consumer import RabbitMQConsumer
from .events.handlers import EventHandlers
from .services.email_service import EmailService

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


def main():
    """Main entry point for Notification Service."""
    logger.info("🚀 Starting Notification Service...")
    
    # Initialize services
    email_service = EmailService(mock_mode=True)  # Mock mode for development
    event_handlers = EventHandlers(email_service)
    
    # Initialize RabbitMQ consumer
    consumer = RabbitMQConsumer(
        rabbitmq_url="amqp://guest:guest@localhost:5672/",
        exchange_name="ecommerce_events",
        queue_name="notification_queue"
    )
    
    try:
        # Connect to RabbitMQ
        consumer.connect()
        
        # Register event handlers
        consumer.register_handler("order.created", event_handlers.handle_order_created)
        consumer.register_handler("order.shipped", event_handlers.handle_order_shipped)
        consumer.register_handler("order.delivered", event_handlers.handle_order_delivered)
        consumer.register_handler("payment.completed", event_handlers.handle_payment_completed)
        
        # Start consuming
        logger.info("✅ Notification Service started successfully!")
        logger.info("📨 Waiting for events...")
        consumer.start_consuming()
        
    except KeyboardInterrupt:
        logger.info("⏹️  Shutting down...")
        consumer.stop()
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

