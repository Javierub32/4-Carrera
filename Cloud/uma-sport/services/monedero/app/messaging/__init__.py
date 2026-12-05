from faststream.rabbit import ExchangeType, RabbitBroker, RabbitExchange

from app.settings import settings

broker = RabbitBroker(settings.rabbit_url)

# Exchange de eventos del monedero (publicación/suscripción)
EVENTOS = RabbitExchange("monedero.eventos", type=ExchangeType.TOPIC, durable=True)
