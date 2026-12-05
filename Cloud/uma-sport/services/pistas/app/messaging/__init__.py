from faststream.rabbit import RabbitBroker

from app.settings import settings

broker = RabbitBroker(settings.rabbit_url)
