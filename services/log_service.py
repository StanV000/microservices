from fastapi import FastAPI
import pika
import json
import threading
import os
import time
import uvicorn
from datetime import datetime
from typing import List, Dict


app = FastAPI()
RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'localhost')

logs: List[Dict] = []

def consume_logs():
    """Consume log messages from RabbitMQ"""
    try:
        print(f"Log Service: Connecting to RabbitMQ at {RABBITMQ_HOST}")
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
        channel = connection.channel()

        # Declare the logs exchange
        channel.exchange_declare(exchange='logs', exchange_type='fanout')
        print("Log Service: Logs exchange declared")

        # Create a temporary queue for this consumer
        result = channel.queue_declare(queue='', exclusive=True)
        queue_name = result.method.queue
        print(f"Log Service: Created queue {queue_name}")

        # Bind the queue to the logs exchange
        channel.queue_bind(exchange='logs', queue=queue_name)
        print("Log Service: Queue bound to logs exchange")

        print("Log Service: Waiting for log messages...")

        def callback(ch, method, properties, body):
            try:
                message = json.loads(body.decode())
                log_entry = {
                    'timestamp': datetime.now().isoformat(),
                    'level': message.get('level', 'INFO'),
                    'service': message.get('service', 'unknown'),
                    'message': message.get('message', ''),
                    'data': message.get('data', {})
                }
                logs.append(log_entry)
                print(f"Log received: {log_entry['service']} - {log_entry['message']}")

                # Keep only last 1000 logs to prevent memory issues
                if len(logs) > 1000:
                    logs.pop(0)

            except Exception as e:
                print(f"Error processing log message: {e}")

        channel.basic_consume(queue=queue_name, on_message_callback=callback, auto_ack=True)
        channel.start_consuming()

    except Exception as e:
        print(f"Error connecting to RabbitMQ: {e}")
        time.sleep(5)  # Wait before retrying
        consume_logs()  # Retry connection

@app.get("/")
def home():
    return {"message": "Log Service running", "total_logs": len(logs)}

@app.get("/logs")
def get_logs(limit: int = 100):
    """Get recent logs"""
    return logs[-limit:] if limit > 0 else logs

@app.get("/logs/{service}")
def get_logs_by_service(service: str, limit: int = 100):
    """Get logs for a specific service"""
    service_logs = [log for log in logs if log['service'] == service]
    return service_logs[-limit:] if limit > 0 else service_logs

@app.get("/logs/level/{level}")
def get_logs_by_level(level: str, limit: int = 100):
    """Get logs by level (INFO, ERROR, WARNING, etc.)"""
    level_logs = [log for log in logs if log['level'].upper() == level.upper()]
    return level_logs[-limit:] if limit > 0 else level_logs

@app.delete("/logs")
def clear_logs():
    """Clear all logs"""
    logs.clear()
    return {"message": "All logs cleared"}

if __name__ == "__main__":
    # Start the log consumer in a separate thread
    consumer_thread = threading.Thread(target=consume_logs, daemon=True)
    consumer_thread.start()

    uvicorn.run(app, host="0.0.0.0", port=8005)  # nosec B104

        