---
aliases:
  - "OpenTelemetry Distributed Tracing (Spans and Context Propagation)"
  - "distributed tracing"
  - "OTel"
  - "context propagation"
domain: "Network Protocols, Clean Architecture, and REST Services"
tags:
  - glossary
---

# OpenTelemetry Distributed Tracing (Spans and Context Propagation)

- **Definition**: An industry standard for tracking distributed request lifecycles across microservices using Spans, Traces, and Metrics.
- **Mechanical Reality**: In Rust, the `tracing` crate integrates with Tokio. A `#[tracing::instrument]` attribute captures function execution durations and parameters into structured spans, propagating trace context headers across network boundaries via W3C TraceContext standards.
- **Architectural Context**: Provides observability across asynchronous Kafka pipelines, HTTP endpoints, and database queries.
- **Curriculum Reference**: [[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]], [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]], [[chapter_17_standalone_linux_binaries,_native_gui_distribution,_and_production_operations|Chapter 17]].

Part of [[Master Systems Architecture Glossary]] → _Network Protocols, Clean Architecture, and REST Services_
