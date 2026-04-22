import pika
from fastapi import FastAPI
import json
import smtplib
from email.mime.text import MIMEText
import threading
import os
import time
import uvicorn

app = FastAPI()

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
            print(f"[Notification] Connection attempt {attempt + 1}/{max_retries} failed: {e}")
            if attempt < max_retries - 1:
                time.sleep(2)
            else:
                raise

connection = create_connection()
channel = connection.channel()

channel.queue_declare(queue='ticket_reserved')
channel.queue_declare(queue='payment_completed')
channel.queue_declare(queue='booking_confirmed')

def callback(ch, method, properties, body):
    data = json.loads(body)
    print(f"[Notification] Received BookingConfirmed: {data}")

    email = data.get("email")
    booking_id = data.get("bookingId")
    message = f"Your booking {booking_id} is confirmed!"
    print(message)

    if email:
        send_email(to_email=email,
            subject="Booking Confirmation",
            body=f"Your booking {booking_id} is confirmed"
        )


def send_email(to_email, subject, body):
    # For testing: just print instead of actually sending
    print(f"[Notification] Email would be sent to {to_email}")
    print(f"  Subject: {subject}")
    print(f"  Body: {body}")
    
    # Uncomment below for actual email sending (requires app password)
    # smpt_server = "smtp.gmail.com"
    # smpt_port = 587
    # sender_email = "your_email@gmail.com" 
    # sender_password = "your_app_password"
    # msg = MIMEText(body)
    # msg['Subject'] = subject
    # msg['From'] = sender_email
    # msg['To'] = to_email
    # with smtplib.SMTP(smpt_server, smpt_port) as server:
    #     server.starttls()
    #     server.login(sender_email, sender_password)
    #     server.send_message(msg)
    #     print(f"[Notification] Sent email to {to_email}")


def start_consumer():
    channel.basic_consume(
        queue='booking_confirmed',
        on_message_callback=callback,
        auto_ack=True
    )
    print("[Notification] Waiting for booking confirmed events...")
    channel.start_consuming()


threading.Thread(target=start_consumer, daemon=True).start()


@app.get("/")
def home():
    return {"message": "Notification Service running"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
