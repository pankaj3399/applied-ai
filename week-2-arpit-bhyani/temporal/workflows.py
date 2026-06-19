from dataclasses import dataclass
from datetime import timedelta

from temporalio import workflow
from temporalio.common import RetryPolicy

with workflow.unsafe.imports_passed_through():
    from activities import (
        process_payment,
        reserve_inventory,
        send_order_confirmation,
    )


@dataclass
class OrderInput:
    order_id: str
    amount: float
    email: str


@dataclass
class OrderResult:
    order_id: str
    inventory_status: str
    payment_status: str
    payment_attempts: int
    confirmation_status: str
    workflow_status: str
    summary: str


@workflow.defn
class OrderWorkflow:
    @workflow.run
    async def run(self, order: OrderInput) -> OrderResult:
        # Step 1: Reserve inventory
        inventory_result = await workflow.execute_activity(
            reserve_inventory,
            order.order_id,
            start_to_close_timeout=timedelta(seconds=10),
        )

        # Step 2: Process payment (with automatic retry on failure)
        payment_result = await workflow.execute_activity(
            process_payment,
            args=[order.order_id, order.amount],
            start_to_close_timeout=timedelta(seconds=10),
            retry_policy=RetryPolicy(
                initial_interval=timedelta(seconds=1),
                backoff_coefficient=2.0,
                maximum_attempts=3,
            ),
        )

        # Step 3: Send confirmation
        confirmation_result = await workflow.execute_activity(
            send_order_confirmation,
            order.email,
            start_to_close_timeout=timedelta(seconds=10),
        )

        payment_attempts = payment_result.get("attempts", 1)

        return OrderResult(
            order_id=order.order_id,
            inventory_status=inventory_result["status"],
            payment_status=payment_result["status"],
            payment_attempts=payment_attempts,
            confirmation_status=confirmation_result["status"],
            workflow_status="completed",
            summary=(
                f"Order {order.order_id} completed after "
                f"{payment_attempts - 1} payment retry"
            ),
        )