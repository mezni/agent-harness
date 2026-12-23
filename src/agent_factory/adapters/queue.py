"""RabbitMQ : les messages ne contiennent que l'identifiant de la tâche."""
import logging
import time

import pika

from agent_factory import config

QUEUE, DEAD = "agent.tasks", "agent.tasks.dead"


def _connect():
    params = pika.URLParameters(config.RABBITMQ_URL)
    params.heartbeat = 0  # un appel LLM long ne doit pas couper la connexion
    connection = pika.BlockingConnection(params)
    channel = connection.channel()
    channel.queue_declare(DEAD, durable=True)
    channel.queue_declare(QUEUE, durable=True, arguments={
        "x-dead-letter-exchange": "", "x-dead-letter-routing-key": DEAD,
    })
    return connection, channel


def publish(task_id: str) -> None:
    connection, channel = _connect()
    try:
        channel.confirm_delivery()
        channel.basic_publish("", QUEUE, task_id.encode(), pika.BasicProperties(delivery_mode=2))
    finally:
        connection.close()


def consume(handler) -> None:
    while True:
        try:
            _, channel = _connect()
            break
        except pika.exceptions.AMQPConnectionError:
            logging.info("RabbitMQ indisponible, nouvel essai dans 3 s")
            time.sleep(3)

    def on_message(ch, method, _properties, body):
        try:
            handler(body.decode())
            ch.basic_ack(method.delivery_tag)
        except Exception:
            logging.exception("Échec du message")
            ch.basic_nack(method.delivery_tag, requeue=False)

    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(QUEUE, on_message)
    channel.start_consuming()
