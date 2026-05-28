from fastapi import FastAPI
import uvicorn
import pika
import json
import os
from datetime import datetime

app = FastAPI()

RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'localhost')

events = [
    {"id": "E1", "name": "Concert", "tickets": 100},
    {"id": "E2", "name": "Football Match", "tickets": 50},
]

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
            'service': 'event-service',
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

@app.get("/")
def home():
    log_message('INFO', 'Home endpoint accessed')
    return {"message": "Event Service running"}

@app.get("/events")
def get_events():
    log_message('INFO', 'Events list requested', {'event_count': len(events)})
    return events

if __name__ == "__main__":
    log_message('INFO', 'Event Service starting up')
    uvicorn.run(app, host="0.0.0.0", port=8000)  # nosec B104