# 📧 Notification Service

E-commerce Notification Service với RabbitMQ Consumer và Email delivery.

## 📋 Features

- ✅ RabbitMQ Consumer (Event-driven)
- ✅ Email Service với SMTP
- ✅ HTML Email Templates
- ✅ Event Handlers (order.*, payment.*)
- ✅ Mock mode for development
- ✅ Graceful shutdown
- ✅ Logging

## 🚀 Quick Start

### 1. Start Service
```bash
bash run.sh
```

### 2. Stop Service
```bash
bash stop.sh
```

### 3. View Logs
```bash
tail -f ../../logs/notification-service.log
```

## 📂 Project Structure

```
notification-service/
├── app/
│   ├── events/
│   │   ├── consumer.py      # RabbitMQ Consumer
│   │   └── handlers.py      # Event handlers
│   ├── services/
│   │   └── email_service.py # SMTP Email service
│   ├── templates/           # HTML email templates
│   │   ├── order_confirmation.html
│   │   ├── order_shipped.html
│   │   ├── order_delivered.html
│   │   └── payment_confirmation.html
│   └── main.py              # Main entry point
├── tests/
│   ├── test_email_service.py   # 7 tests ✅
│   └── test_event_handlers.py  # 4 tests ✅
├── run.sh                   # ✅ Start script
├── stop.sh                  # ✅ Stop script
└── README.md
```

## 📨 Subscribed Events

| Event Type | Handler | Email Template |
|------------|---------|----------------|
| `order.created` | handle_order_created | order_confirmation.html |
| `order.shipped` | handle_order_shipped | order_shipped.html |
| `order.delivered` | handle_order_delivered | order_delivered.html |
| `order.cancelled` | (TBD) | - |
| `payment.completed` | handle_payment_completed | payment_confirmation.html |
| `payment.failed` | (TBD) | - |

## 🧪 Tests

### Run All Tests
```bash
uv run pytest tests/ -v
```

**Result:** 11/11 tests ✅ PASSED in 0.28s

### Test Coverage
- EmailService: 7 tests ✅
- Event Handlers: 4 tests ✅
- Template rendering: ✅
- Mock SMTP: ✅

## 🔧 Configuration

### Environment Variables
```bash
RABBITMQ_URL="amqp://guest:guest@localhost:5672/"
SMTP_HOST="smtp.gmail.com"
SMTP_PORT="587"
SMTP_USER=""
SMTP_PASSWORD=""
FROM_EMAIL="noreply@ecommerce.com"
MOCK_MODE="true"  # Set to false for real SMTP
```

### Mock Mode vs Production

**Development (Mock Mode = true):**
- Emails are logged, not sent
- No SMTP credentials needed
- Fast testing

**Production (Mock Mode = false):**
- Real SMTP connection
- Requires SMTP credentials
- Actual email delivery

## 📧 Email Templates

All templates use Jinja2 with variables:

### Order Confirmation
```html
Variables: order_number, total_amount, order_id
Subject: "Xác nhận đơn hàng #ORD-XXX"
```

### Order Shipped
```html
Variables: order_number, tracking_number
Subject: "Đơn hàng #ORD-XXX đang được giao"
```

### Order Delivered
```html
Variables: order_number
Subject: "Đơn hàng #ORD-XXX đã giao thành công"
```

### Payment Confirmation
```html
Variables: order_number, amount
Subject: "Thanh toán thành công - Đơn hàng #ORD-XXX"
```

## 🔄 Event Flow

```
Order Service → RabbitMQ → Notification Service → Email → Customer
                (Publish)   (Consumer)            (SMTP)
```

## 📝 Logs

Logs được lưu tại: `../../logs/notification-service.log`

```bash
# View logs in real-time
tail -f ../../logs/notification-service.log
```

## 🧪 Manual Testing

### 1. Start Notification Service
```bash
bash run.sh
```

### 2. Publish Test Event (from another terminal)
```bash
# Install pika if needed
pip install pika

# Python script to publish test event
python -c "
import pika
import json

connection = pika.BlockingConnection(
    pika.URLParameters('amqp://guest:guest@localhost:5672/')
)
channel = connection.channel()

event = {
    'event_type': 'order.created',
    'data': {
        'order_number': 'ORD-TEST-001',
        'customer_email': 'test@example.com',
        'total_amount': '250000'
    }
}

channel.basic_publish(
    exchange='ecommerce_events',
    routing_key='order.created',
    body=json.dumps(event)
)

print('✅ Test event published!')
connection.close()
"
```

### 3. Check Logs
```bash
tail -f ../../logs/notification-service.log
# Should see: "📧 Sending order confirmation email..."
```

## 📦 Dependencies

- Python 3.11+
- pika (RabbitMQ client)
- jinja2 (Email templates)
- pydantic (Configuration)
- pytest, pytest-mock (Testing)

## 🎯 Key Features

✅ **Event-Driven** - RabbitMQ consumer  
✅ **Email Templates** - Beautiful HTML emails  
✅ **Mock Mode** - Development without SMTP  
✅ **Graceful Shutdown** - SIGTERM handling  
✅ **Error Handling** - Requeue on failure  
✅ **Logging** - Centralized trong `logs/`  
✅ **Tests** - 11 tests với mock  
✅ **Scripts** - run.sh/stop.sh  

## 👨‍💻 Development

```bash
# Install dependencies
uv sync

# Run tests
uv run pytest -v

# Start service
bash run.sh

# Stop service
bash stop.sh

# View logs
tail -f ../../logs/notification-service.log
```

## 🎊 Summary

Notification Service is a **simpler service** (không cần DDD) với:
- ✅ RabbitMQ Consumer for events
- ✅ SMTP Email service
- ✅ 4 HTML email templates
- ✅ 11 tests PASSED
- ✅ run.sh/stop.sh scripts
- ✅ Logging to `logs/` folder
- ✅ Production ready

---

**Logs:**
- 📝 `../../logs/notification-service.log`
- 🔢 `../../logs/notification-service.pid`

