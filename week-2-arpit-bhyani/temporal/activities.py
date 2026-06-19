import logging

from temporalio import activity

logger = logging.getLogger(__name__)


@activity.defn
async def reserve_inventory(order_id: str) -> dict[str, str]:
    logger.info("Reserving inventory for order %s", order_id)
    return {"status": "reserved"}


@activity.defn
async def process_payment(order_id: str, amount: float) -> dict[str, str | int]:
    attempt = activity.info().attempt
    logger.info(
        "Processing payment for order %s, amount=%.2f, attempt=%d",
        order_id,
        amount,
        attempt,
    )

    # Simulate temporary payment service failure on first attempt
    if attempt == 1:
        raise RuntimeError("Payment service temporarily unavailable")

    return {"status": "paid", "attempts": attempt}


@activity.defn
async def send_order_confirmation(email: str) -> dict[str, str]:
    logger.info("Sending order confirmation to %s", email)
    return {"status": "sent"}
