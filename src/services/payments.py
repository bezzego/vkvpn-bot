from src.config import settings
from src.logs import getLogger
from yoomoney import Client, Quickpay
from uuid import uuid4

logger = getLogger(__name__)

client = Client(settings.payments.token)


async def create_payment(tariff, price):
    """Создание юмани платежа"""
    label = str(uuid4())
    payment = Quickpay(
        receiver=str(client.account_info().account),
        quickpay_form="shop",
        targets=f"Покупка тарифа {tariff.name}",
        paymentType="SB",
        sum=price,
        label=label)
    return payment.redirected_url, label


async def check_payment(label: str):
    """Проверка статуса юмани платежа"""
    history = client.operation_history(label=label)
    for operation in history.operations:
        logger.info(f"Payment check: t: {operation.title}, am: {operation.amount}, status: {operation.status}, l: {operation.label}")
        if operation.status == "success":
            return True
    logger.debug(f"Payment not found: l: {label}")
