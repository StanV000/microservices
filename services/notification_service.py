import pika
from fastapi import FastAPI
import json
import smtplib
from email.mime.text import MIMEText
import threading
import os
import time
import uvicorn

#MANUAL IMPLEMENTATION

app = FastAPI()

RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'localhost')

connected = pika.BlockingConnection(
                pika.ConnectionParameters(host=RABBITMQ_HOST, connection_attempts=3, retry_delay=2)
            )

channel = connected.channel()

channel.queue_declare(queue='ticket_reserved')
channel.queue_declare(queue='payment_completed')
channel.queue_declare(queue='booking_confirmed')

def callback(ch, method, properties, body):
    data = json.loads(body)
    print(f"Notification event received: {data}", flush=True)

    booking_id = data.get("bookingId")
    message = f"Your booking {booking_id} is confirmed"
    print(message, flush=True)
    print(booking_id, flush=True)


def notification(subject, body):
    print(f"Notification: {subject} - {body}", flush=True)
   

def start_consumer():
    channel.basic_consume(
        queue='booking_confirmed',
        on_message_callback=callback,
        auto_ack=True
    )
    channel.start_consuming()


threading.Thread(target=start_consumer, daemon=True).start()


@app.get("/")
def home():
    return {"running notifcation service"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)  # nosec B104
