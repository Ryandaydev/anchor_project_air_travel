
import os
import time

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
    OTLPSpanExporter,
)


def main():
    # Verify configuration without exposing credentials
    required_vars = [
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "OTEL_EXPORTER_OTLP_HEADERS",
        "OTEL_EXPORTER_OTLP_PROTOCOL",
    ]

    for name in required_vars:
        if not os.getenv(name):
            raise RuntimeError(f"Missing environment variable: {name}")

    if os.environ["OTEL_EXPORTER_OTLP_PROTOCOL"] != "http/protobuf":
        raise RuntimeError("This test requires OTLP HTTP/protobuf")

    print("OpenTelemetry configuration found.")
    print("Creating test trace...")

    resource = Resource.create({
        "service.name": "air-travel-api-test",
        "service.namespace": "anchor-project",
        "deployment.environment.name": "development",
    })

    provider = TracerProvider(resource=resource)

    # Use synchronous exporting for a simple connection test
    provider.add_span_processor(
        SimpleSpanProcessor(OTLPSpanExporter(timeout=10))
    )

    tracer = provider.get_tracer("anchor-project-test")

    with tracer.start_as_current_span("grafana-connection-test") as span:
        span.set_attribute("test.type", "direct-otlp")
        span.set_attribute("test.source", "github-codespaces")
        span.set_attribute("project", "air-travel")

        print(
            f"Trace ID: {span.get_span_context().trace_id:032x}"
        )

        time.sleep(0.1)

    provider.shutdown()

    print("Test complete. Check for exporter errors above.")


if __name__ == "__main__":
    main()
