from fastapi import FastAPI
import uuid
import pika
import json
import threading
import os
import time
import uvicorn
from datetime import datetime

app = FastAPI()

# In-memory storage
bookings = {}

# Get RabbitMQ host from environment or use localhost
RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'localhost')

def log_message(level: str, message: str, data: dict = None):
    """Send log message to RabbitMQ"""
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
        channel = connection.channel()
        
        # Declare the logs exchange
        channel.exchange_declare(exchange='logs', exchange_type='fanout')
        
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'level': level,
            'service': 'booking-service',
            'message': message,
            'data': data or {}
        }
        
        channel.basic_publish(
            exchange='logs',
            routing_key='',
            body=json.dumps(log_entry)
        )
        
        connection.close()
    except Exception as e:
        print(f"Failed to send log message: {e}")

# Retry logic for RabbitMQ connection
def create_connection():
    max_retries = 10
    for attempt in range(max_retries):
        try:
            return pika.BlockingConnection(
                pika.ConnectionParameters(host=RABBITMQ_HOST, connection_attempts=3, retry_delay=2)
            )
        except Exception as e:
            log_message('ERROR', f'Connection attempt {attempt + 1}/{max_retries} failed', {'error': str(e)})
            if attempt < max_retries - 1:
                time.sleep(2)
            else:
                raise

connection = create_connection()
publish_channel = connection.channel()

publish_channel.queue_declare(queue='ticket_reserved')
publish_channel.queue_declare(queue='payment_completed')
publish_channel.queue_declare(queue='booking_confirmed')


def publish_message(queue_name: str, message: dict):
    try:
        publish_connection = create_connection()
        publish_chan = publish_connection.channel()
        publish_chan.queue_declare(queue=queue_name)
        publish_chan.basic_publish(
            exchange='',
            routing_key=queue_name,
            body=json.dumps(message)
        )
        publish_connection.close()
    except Exception as e:
        log_message('ERROR', f'Failed to publish message to {queue_name}', {
            'error': str(e),
            'queue': queue_name,
            'message': message
        })


@app.post("/book")
def create_booking(event_id: str, tickets: int):
    booking_id = str(uuid.uuid4())

    booking = {
        "bookingId": booking_id,
        "eventId": event_id,
        "tickets": tickets,
        "status": "PENDING"
    }

    bookings[booking_id] = booking

    event = {
        "bookingId": booking_id,
        "eventId": event_id,
        "tickets": tickets
    }

    publish_message('ticket_reserved', event)

    log_message('INFO', 'Booking created and ticket reservation sent', {
        'booking_id': booking_id,
        'event_id': event_id,
        'tickets': tickets
    })

    return booking


def payment_callback(ch, method, properties, body):
    data = json.loads(body)
    booking_id = data["bookingId"]

    log_message('INFO', 'Payment completed received', {'booking_id': booking_id, 'data': data})

    if booking_id in bookings:
        bookings[booking_id]["status"] = "CONFIRMED"

        confirm_event = {
            "bookingId": booking_id,
            "status": "CONFIRMED"
        }

        publish_message('booking_confirmed', confirm_event)

        log_message('INFO', 'Booking confirmed and notification sent', {
            'booking_id': booking_id,
            'status': 'CONFIRMED'
        })


def start_consumer():
    consumer_connection = create_connection()
    consumer_channel = consumer_connection.channel()
    consumer_channel.queue_declare(queue='payment_completed')

    log_message('INFO', 'Starting payment consumer')
    consumer_channel.basic_consume(
        queue='payment_completed',
        on_message_callback=payment_callback,
        auto_ack=True
    )
    log_message('INFO', 'Waiting for payment events')
    consumer_channel.start_consuming()

threading.Thread(target=start_consumer, daemon=True).start()

@app.get("/bookings")
def list_bookings():
    return {"bookings": bookings}

@app.get("/bookings/{booking_id}")
def get_booking(booking_id: str):
    if booking_id in bookings:
        return bookings[booking_id]
    return {"error": "Booking not found"}

@app.get("/")
def home():
    log_message('INFO', 'Home endpoint accessed')
    return {"message": "Booking Service running"}

if __name__ == "__main__":
    log_message('INFO', 'Booking Service starting up')
    uvicorn.run(app, host="0.0.0.0", port=8002)  # nosec B104