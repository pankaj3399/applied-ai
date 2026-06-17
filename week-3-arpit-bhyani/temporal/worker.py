import asyncio
import logging

from temporalio.client import Client
from temporalio.worker import Worker

from activities import (
    process_payment,
    reserve_inventory,
    send_order_confirmation,
)
from workflows import OrderWorkflow

TASK_QUEUE = "order-task-queue"


async def main() -> None:
    logging.basicConfig(level=logging.INFO)

    client = await Client.connect("localhost:7233")

    worker = Worker(
        client,
        task_queue=TASK_QUEUE,
        workflows=[OrderWorkflow],
        activities=[
            reserve_inventory,
            process_payment,
            send_order_confirmation,
        ],
    )

    print(f"Worker started on task queue: {TASK_QUEUE}")
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())