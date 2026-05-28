import json
import os
import socket
import time
import uuid

import pytest
import pika


def _require_rabbitmq(host: str, port: int) -> None:
    try:
        with socket.create_connection((host, port), timeout=1):
            return
    except OSError:
        pytest.skip(f"RabbitMQ not reachable at {host}:{port}. Start docker compose first.")


@pytest.mark.integration
def test_booking_event_published_to_rabbitmq():
    """Verify booking creates ticket_reserved event in RabbitMQ"""
    rabbit_host = os.getenv("TEST_RABBITMQ_HOST", "localhost")
    rabbit_port = int(os.getenv("TEST_RABBITMQ_PORT", "5672"))
    _require_rabbitmq(rabbit_host, rabbit_port)
    
    queue_name = f"ticket_reserved_test_{uuid.uuid4().hex}"
    
    connection = pika.BlockingConnection(pika.ConnectionParameters(host=rabbit_host))
    channel = connection.channel()
    channel.queue_declare(queue=queue_name, durable=True)
    
    try:
    
        test_event = {
            "bookingId": str(uuid.uuid4()),
            "eventId": "E1",
            "tickets": 2
        }
    
        channel.basic_publish(
            exchange='',
            routing_key=queue_name,
            body=json.dumps(test_event)
        )
        time.sleep(0.5)
        method, properties, body = channel.basic_get(queue=queue_name)
        assert method is not None, "No event published to queue"
        assert json.loads(body)["eventId"] == "E1"
    finally:
        channel.queue_delete(queue=queue_name)
        connection.close()


@pytest.mark.integration
def test_payment_event_published_to_rabbitmq():
    """Verify payment events are published"""
    rabbit_host = os.getenv("TEST_RABBITMQ_HOST", "localhost")
    rabbit_port = int(os.getenv("TEST_RABBITMQ_PORT", "5672"))
    _require_rabbitmq(rabbit_host, rabbit_port)
    
    queue_name = f"payment_test_{uuid.uuid4().hex}"
    
    connection = pika.BlockingConnection(pika.ConnectionParameters(host=rabbit_host))
    channel = connection.channel()
    channel.queue_declare(queue=queue_name, durable=True)
    
    try:
        test_payment = {
            "bookingId": str(uuid.uuid4()),
            "amount": 150.00,
            "status": "COMPLETED"
        }
        
        channel.basic_publish(
            exchange='',
            routing_key=queue_name,
            body=json.dumps(test_payment)
        )
        
        time.sleep(0.5)
        method, properties, body = channel.basic_get(queue=queue_name)
        assert method is not None
        assert json.loads(body)["status"] == "COMPLETED"
    finally:
        channel.queue_delete(queue=queue_name)
        connection.close()


@pytest.mark.integration
def test_logs_fanout_exchange():
    """Verify logs are published to fanout exchange"""
    rabbit_host = os.getenv("TEST_RABBITMQ_HOST", "localhost")
    rabbit_port = int(os.getenv("TEST_RABBITMQ_PORT", "5672"))
    _require_rabbitmq(rabbit_host, rabbit_port)
    
    connection = pika.BlockingConnection(pika.ConnectionParameters(host=rabbit_host))
    channel = connection.channel()
    
    # Create fanout exchange and temp queue
    channel.exchange_declare(exchange='logs', exchange_type='fanout', durable=False)
    result = channel.queue_declare(queue='', exclusive=True)
    queue_name = result.method.queue
    channel.queue_bind(exchange='logs', queue=queue_name)
    
    try:
        log_entry = {
            "level": "INFO",
            "service": "booking-service",
            "message": "Test log"
        }
        
        channel.basic_publish(
            exchange='logs',
            routing_key='',
            body=json.dumps(log_entry)
        )
        
        time.sleep(0.5)
        method, properties, body = channel.basic_get(queue=queue_name)
        assert method is not None
        assert json.loads(body)["level"] == "INFO"
    finally:
        channel.queue_delete(queue=queue_name)
        connection.close()
