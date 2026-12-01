---
aliases:
  - "Tower"
  - "Tower middleware"
  - "Service trait"
  - "Layer trait"
description: "The foundational abstractions for composable networking clients and servers in the Rust ecosystem."
type: "glossary-term"
domain: "Network Protocols, Clean Architecture, and REST Services"
part: 3
part_title: "Enterprise Backend Services, Persistence & Event Streaming"
introduced_in: "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
chapters:
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
prerequisites:
  - "[[Traits]]"
  - "[[Future Trait]]"
related:
  - "[[Extractor Pattern]]"
  - "[[OpenTelemetry]]"
tags:
  - "glossary"
---

# Tower `Service` and `Layer`

- **Definition**: The foundational abstractions for composable networking clients and servers in the Rust ecosystem.
    - `Service`: A trait defining an asynchronous function from a `Request` to a `Response`: `fn call(&mut self, req: Request) -> Future<Response>`.
    - `Layer`: A middleware decorator taking an inner `Service` and returning a wrapped outer `Service`.
- **Mechanical Reality**: Middlewares compile into layered onion architectures. Requests traverse the outer layers (tracing, timeouts, rate-limiting) before reaching the inner routing handler.
- **Architectural Context**: Standardizes distributed tracing, cross-origin resource sharing (CORS), and request timeout enforcement across all HTTP microservices.
- **Curriculum Reference**: [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]].

Part of [[Master Systems Architecture Glossary]] → _Network Protocols, Clean Architecture, and REST Services_
