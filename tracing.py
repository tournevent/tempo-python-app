"""
OpenTelemetry tracing configuration for sending traces to Tempo.
"""

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource, SERVICE_NAME


def setup_tracing(
    service_name: str = "python-tempo-app",
    tempo_endpoint: str = "https://tempo.robotinfra.com/otlp/v1/traces",
    headers: dict = None
):
    """
    Configure OpenTelemetry to send traces to Tempo via OTLP/HTTP.

    Args:
        service_name: Name of the service for trace identification
        tempo_endpoint: Tempo OTLP endpoint URL
        headers: Optional authentication headers for Tempo
    """
    # Create a resource with service name
    resource = Resource(attributes={
        SERVICE_NAME: service_name
    })

    # Create tracer provider with resource
    provider = TracerProvider(resource=resource)

    # Configure OTLP HTTP exporter
    otlp_exporter = OTLPSpanExporter(
        endpoint=tempo_endpoint,
        headers=headers or {}
    )

    # Add batch span processor for efficient export
    processor = BatchSpanProcessor(otlp_exporter)
    provider.add_span_processor(processor)

    # Set the global tracer provider
    trace.set_tracer_provider(provider)

    print(f"✓ OpenTelemetry configured")
    print(f"  Service: {service_name}")
    print(f"  Endpoint: {tempo_endpoint}")

    return trace.get_tracer(__name__)


def get_tracer(name: str = __name__):
    """
    Get a tracer instance for creating spans.

    Args:
        name: Name for the tracer (typically __name__)

    Returns:
        Tracer instance
    """
    return trace.get_tracer(name)
