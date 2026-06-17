import asyncio
import json
import logging
from dataclasses import asdict

from temporalio.client import Client

from workflows import OrderInput, OrderWorkflow

TASK_QUEUE = "order-task-queue"

# Hardcoded sample order — no external input
SAMPLE_ORDER = OrderInput(
    order_id="ORD-1001",
    amount=99.99,
    email="customer@example.com",
)


async def main() -> None:
    logging.basicConfig(level=logging.INFO)

    client = await Client.connect("localhost:7233")

    handle = await client.start_workflow(
        OrderWorkflow.run,
        SAMPLE_ORDER,
        id=f"order-workflow-{SAMPLE_ORDER.order_id}",
        task_queue=TASK_QUEUE,
    )

    print(f"Started workflow: {handle.id}")

    result = await handle.result()

    print("\n--- Final Structured Result ---")
    print(json.dumps(asdict(result), indent=2))


if __name__ == "__main__":
    asyncio.run(main())