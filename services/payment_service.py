import pika
import json
import os

def callback(ch, method, properties, body):
    data = json.loads(body)
    

    result = {
        "bookingId": data["bookingId"],
        "status": "success"
    }

    channel.basic_publish(
        exchange='',
        routing_key='payment_completed',
        body=json.dumps(result)
    )

    print(f"payment sent")

def create_connection():
    while True:
        try:
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=os.getenv('RABBITMQ_HOST', 'localhost'),
                )
            )
            return connection
        except pika.exceptions.AMQPConnectionError:
            print("retrying connecting")



connection = create_connection()
channel = connection.channel()

channel.queue_declare(queue='ticket_reserved')
channel.queue_declare(queue='payment_completed')

channel.basic_consume(
    queue='ticket_reserved',
    on_message_callback=callback,
    auto_ack=True
)

print("payment service started")
channel.start_consuming()