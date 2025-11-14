"""RabbitMQ Consumer for Notification Service"""
import pika
import json
import logging
from typing import Callable

logger = logging.getLogger(__name__)


class RabbitMQConsumer:
    """
    RabbitMQ Consumer for receiving events.
    Subscribes to order.* and payment.* events.
    """
    
    def __init__(
        self,
        rabbitmq_url: str = "amqp://guest:guest@localhost:5672/",
        exchange_name: str = "ecommerce_events",
        queue_name: str = "notification_queue"
    ):
        self.rabbitmq_url = rabbitmq_url
        self.exchange_name = exchange_name
        self.queue_name = queue_name
        self.connection = None
        self.channel = None
        self.handlers = {}
    
    def connect(self):
        """Connect to RabbitMQ."""
        try:
            parameters = pika.URLParameters(self.rabbitmq_url)
            self.connection = pika.BlockingConnection(parameters)
            self.channel = self.connection.channel()
            
            # Declare exchange
            self.channel.exchange_declare(
                exchange=self.exchange_name,
                exchange_type='topic',
                durable=True
            )
            
            # Declare queue
            self.channel.queue_declare(queue=self.queue_name, durable=True)
            
            # Bind queue to exchange with routing keys
            routing_keys = [
                "order.created",
                "order.confirmed",
                "order.shipped",
                "order.delivered",
                "order.cancelled",
                "payment.completed",
                "payment.failed"
            ]
            
            for routing_key in routing_keys:
                self.channel.queue_bind(
                    exchange=self.exchange_name,
                    queue=self.queue_name,
                    routing_key=routing_key
                )
            
            logger.info(f"✅ Connected to RabbitMQ: {self.exchange_name}")
            logger.info(f"✅ Subscribed to routing keys: {routing_keys}")
            
        except Exception as e:
            logger.error(f"❌ Failed to connect to RabbitMQ: {e}")
            raise
    
    def register_handler(self, event_type: str, handler: Callable):
        """Register event handler."""
        self.handlers[event_type] = handler
        logger.info(f"✅ Registered handler for: {event_type}")
    
    def _callback(self, ch, method, properties, body):
        """Callback for processing messages."""
        try:
            # Parse event
            event_data = json.loads(body.decode('utf-8'))
            event_type = event_data.get('event_type')
            
            logger.info(f"📨 Received event: {event_type}")
            
            # Find handler
            handler = self.handlers.get(event_type)
            if handler:
                handler(event_data)
                logger.info(f"✅ Event processed: {event_type}")
            else:
                logger.warning(f"⚠️  No handler for event: {event_type}")
            
            # Acknowledge message
            ch.basic_ack(delivery_tag=method.delivery_tag)
            
        except Exception as e:
            logger.error(f"❌ Error processing event: {e}")
            # Negative acknowledgment - requeue message
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
    
    def start_consuming(self):
        """Start consuming messages."""
        try:
            self.channel.basic_qos(prefetch_count=1)
            self.channel.basic_consume(
                queue=self.queue_name,
                on_message_callback=self._callback
            )
            
            logger.info("🚀 Starting to consume messages...")
            self.channel.start_consuming()
            
        except KeyboardInterrupt:
            logger.info("⏹️  Stopping consumer...")
            self.stop()
        except Exception as e:
            logger.error(f"❌ Error in consumer: {e}")
            raise
    
    def stop(self):
        """Stop consuming and close connection."""
        if self.channel:
            self.channel.stop_consuming()
        if self.connection:
            self.connection.close()
        logger.info("✅ Consumer stopped")

