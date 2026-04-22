import pika
import json
import time
import os

def callback(ch, method, properties, body):
    data = json.loads(body)
    print(f"[Payment] Received TicketReserved: {data}")

    # simulate processing
    time.sleep(2)

    result = {
        "bookingId": data["bookingId"],
        "status": "success"
    }

    channel.basic_publish(
        exchange='',
        routing_key='payment_completed',
        body=json.dumps(result)
    )

    print(f"[Payment] Sent PaymentCompleted: {result}")

# Get RabbitMQ host from environment or use localhost
RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'localhost')

# Retry logic for RabbitMQ connection
def create_connection():
    max_retries = 10
    for attempt in range(max_retries):
        try:
            return pika.BlockingConnection(
                pika.ConnectionParameters(host=RABBITMQ_HOST, connection_attempts=3, retry_delay=2)
            )
        except Exception as e:
            print(f"[Payment] Connection attempt {attempt + 1}/{max_retries} failed: {e}")
            if attempt < max_retries - 1:
                time.sleep(2)
            else:
                raise

connection = create_connection()
channel = connection.channel()

channel.queue_declare(queue='ticket_reserved')
channel.queue_declare(queue='payment_completed')

channel.basic_consume(
    queue='ticket_reserved',
    on_message_callback=callback,
    auto_ack=True
)

print("[Payment] Waiting for messages...")
channel.start_consuming()