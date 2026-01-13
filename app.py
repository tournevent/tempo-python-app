"""
Example Python application demonstrating OpenTelemetry tracing with Tempo.
"""

import time
import random
from tracing import setup_tracing, get_tracer
from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode


def process_order(order_id: str, tracer):
    """Simulate order processing with nested spans."""
    with tracer.start_as_current_span("process_order") as span:
        span.set_attribute("order.id", order_id)
        span.set_attribute("order.type", "online")

        # Validate order
        validate_order(order_id, tracer)

        # Calculate total
        total = calculate_total(order_id, tracer)
        span.set_attribute("order.total", total)

        # Process payment
        payment_success = process_payment(order_id, total, tracer)

        if payment_success:
            span.set_status(Status(StatusCode.OK))
            span.add_event("order_completed", {"order.id": order_id})
        else:
            span.set_status(Status(StatusCode.ERROR, "Payment failed"))
            span.add_event("order_failed", {"order.id": order_id, "reason": "payment_declined"})

        return payment_success


def validate_order(order_id: str, tracer):
    """Validate order details."""
    with tracer.start_as_current_span("validate_order") as span:
        span.set_attribute("order.id", order_id)
        time.sleep(0.1)  # Simulate validation time
        span.add_event("validation_completed")


def calculate_total(order_id: str, tracer):
    """Calculate order total."""
    with tracer.start_as_current_span("calculate_total") as span:
        span.set_attribute("order.id", order_id)
        time.sleep(0.05)  # Simulate calculation

        items = random.randint(1, 5)
        total = round(random.uniform(10.0, 100.0), 2)

        span.set_attribute("order.items", items)
        span.set_attribute("order.subtotal", total)

        return total


def process_payment(order_id: str, amount: float, tracer):
    """Process payment for the order."""
    with tracer.start_as_current_span("process_payment") as span:
        span.set_attribute("order.id", order_id)
        span.set_attribute("payment.amount", amount)
        span.set_attribute("payment.method", "credit_card")

        time.sleep(0.2)  # Simulate payment processing

        # Simulate occasional payment failures
        success = random.random() > 0.2

        if success:
            span.add_event("payment_approved", {"transaction.id": f"txn_{random.randint(1000, 9999)}"})
            span.set_status(Status(StatusCode.OK))
        else:
            span.add_event("payment_declined", {"reason": "insufficient_funds"})
            span.set_status(Status(StatusCode.ERROR, "Payment declined"))

        return success


def fetch_user_data(user_id: str, tracer):
    """Simulate fetching user data from database."""
    with tracer.start_as_current_span("fetch_user_data") as span:
        span.set_attribute("user.id", user_id)
        span.set_attribute("db.system", "postgresql")
        span.set_attribute("db.operation", "SELECT")

        time.sleep(0.15)  # Simulate DB query

        span.add_event("user_data_fetched", {
            "user.name": f"user_{user_id}",
            "user.tier": random.choice(["gold", "silver", "bronze"])
        })


def main():
    """Main application entry point."""
    # Setup OpenTelemetry tracing
    tracer = setup_tracing(
        service_name="python-demo-app",
        tempo_endpoint="https://tempo.robotinfra.com/otlp/v1/traces"
    )

    print("\n=== Starting application with OpenTelemetry tracing ===\n")

    # Simulate multiple transactions
    for i in range(5):
        order_id = f"order_{1000 + i}"
        user_id = f"user_{random.randint(100, 200)}"

        with tracer.start_as_current_span("handle_request") as root_span:
            root_span.set_attribute("http.method", "POST")
            root_span.set_attribute("http.route", "/api/orders")
            root_span.set_attribute("user.id", user_id)

            print(f"Processing {order_id} for {user_id}...")

            # Fetch user data
            fetch_user_data(user_id, tracer)

            # Process order
            success = process_order(order_id, tracer)

            if success:
                print(f"  ✓ {order_id} completed successfully")
                root_span.set_status(Status(StatusCode.OK))
            else:
                print(f"  ✗ {order_id} failed")
                root_span.set_status(Status(StatusCode.ERROR))

        time.sleep(0.5)  # Delay between requests

    print("\n=== Application finished ===")
    print("Traces have been sent to Tempo at https://tempo.robotinfra.com")
    print("\nWait a few seconds for traces to be ingested, then query Tempo to see the results.")

    # Give time for traces to be exported
    time.sleep(2)


if __name__ == "__main__":
    main()
