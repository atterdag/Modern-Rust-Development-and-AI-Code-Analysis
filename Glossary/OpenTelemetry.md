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
- **Curriculum Reference**: [[Chapter 6 - Architectural Introspection and Living Documentation from Code|Chapter 6]], [[Chapter 7 - Production REST API Architecture with Axum|Chapter 7]], [[Chapter 17 - Standalone Linux Binaries, Native GUI Distribution, and Production Operations|Chapter 17]].

Part of [[Master Systems Architecture Glossary]] → _Network Protocols, Clean Architecture, and REST Services_
