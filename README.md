# Python OpenTelemetry with Tempo

A Python application demonstrating distributed tracing using OpenTelemetry with Grafana Tempo.

## Overview

This application shows how to:
- Configure OpenTelemetry SDK for Python
- Send traces to Tempo via OTLP/HTTP protocol
- Create spans with attributes and events
- Implement nested spans for distributed tracing
- Handle trace status and error conditions

## Architecture

```
┌─────────────────┐
│ Python App      │
│ (app.py)        │
│                 │
│ OpenTelemetry   │
│ SDK             │
└────────┬────────┘
         │ OTLP/HTTP
         │
         ▼
┌─────────────────┐
│ Tempo Server    │
│ tempo.robotinfra│
│ .com            │
└─────────────────┘
```

## Prerequisites

- Python 3.8+
- pip
- Network access to https://tempo.robotinfra.com

## Installation

1. Create a virtual environment:
```bash
cd /workspace/tempo-python-app
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Example

Run the demo application:
```bash
python app.py
```

This will:
- Configure OpenTelemetry to send traces to Tempo
- Generate sample traces simulating order processing
- Create nested spans showing the complete request flow
- Send traces to the Tempo server

### Custom Integration

Use the `tracing.py` module in your own application:

```python
from tracing import setup_tracing, get_tracer

# Initialize tracing
tracer = setup_tracing(
    service_name="my-service",
    tempo_endpoint="https://tempo.robotinfra.com/otlp/v1/traces"
)

# Create spans
with tracer.start_as_current_span("my_operation") as span:
    span.set_attribute("user.id", "123")
    span.add_event("processing_started")

    # Your code here
    do_work()

    span.add_event("processing_completed")
```

## Configuration

### Environment Variables

You can configure the application using environment variables:

```bash
export OTEL_SERVICE_NAME="my-service"
export OTEL_EXPORTER_OTLP_ENDPOINT="https://tempo.robotinfra.com/otlp/v1/traces"
```

### Authentication

If your Tempo instance requires authentication, add headers:

```python
tracer = setup_tracing(
    service_name="my-service",
    tempo_endpoint="https://tempo.robotinfra.com/otlp/v1/traces",
    headers={
        "Authorization": "Bearer YOUR_TOKEN"
    }
)
```

## Tracing Features

### Span Attributes

Add custom attributes to spans:
```python
span.set_attribute("http.method", "GET")
span.set_attribute("http.status_code", 200)
span.set_attribute("user.id", "user_123")
```

### Span Events

Add events to mark important moments:
```python
span.add_event("cache_hit", {"cache.key": "user_data"})
span.add_event("database_query", {"query": "SELECT * FROM users"})
```

### Span Status

Set span status to indicate success or failure:
```python
from opentelemetry.trace import Status, StatusCode

# Success
span.set_status(Status(StatusCode.OK))

# Error
span.set_status(Status(StatusCode.ERROR, "Database connection failed"))
```

### Nested Spans

Create child spans to represent sub-operations:
```python
with tracer.start_as_current_span("parent_operation") as parent:
    parent.set_attribute("operation.type", "batch")

    for item in items:
        with tracer.start_as_current_span("child_operation") as child:
            child.set_attribute("item.id", item.id)
            process_item(item)
```

## Querying Traces in Tempo

After running the application, view traces in Grafana:

1. Access Grafana Explore
2. Select Tempo datasource
3. Search by:
   - Service name: `python-demo-app`
   - Span name: `handle_request`, `process_order`, etc.
   - Attributes: `order.id`, `user.id`, etc.

Example TraceQL queries:
```
{ service.name = "python-demo-app" }
{ span.http.method = "POST" }
{ resource.service.name = "python-demo-app" && span.order.id =~ "order_.*" }
```

## File Structure

```
tempo-python-app/
├── app.py              # Example application
├── tracing.py          # OpenTelemetry configuration
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Dependencies

- `opentelemetry-api` - OpenTelemetry API
- `opentelemetry-sdk` - OpenTelemetry SDK implementation
- `opentelemetry-exporter-otlp-proto-http` - OTLP HTTP exporter
- `opentelemetry-instrumentation-*` - Auto-instrumentation libraries

## Troubleshooting

### Traces not appearing in Tempo

1. Check network connectivity:
```bash
curl -v https://tempo.robotinfra.com/otlp/v1/traces
```

2. Verify endpoint configuration in code
3. Check for authentication requirements
4. Wait a few seconds for trace ingestion

### Import errors

Ensure virtual environment is activated and dependencies installed:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Permission errors

Check that you have write access to the directory for creating virtual environment.

## Next Steps

- Add auto-instrumentation for web frameworks (Flask, FastAPI)
- Integrate with your existing Python application
- Configure sampling for high-volume services
- Add metrics and logs correlation
- Set up alerts based on trace data

## Resources

- [OpenTelemetry Python Documentation](https://opentelemetry.io/docs/instrumentation/python/)
- [Grafana Tempo Documentation](https://grafana.com/docs/tempo/latest/)
- [OTLP Specification](https://opentelemetry.io/docs/specs/otlp/)
