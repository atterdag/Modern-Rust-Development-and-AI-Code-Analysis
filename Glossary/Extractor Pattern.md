---
aliases:
  - "Extractor Pattern (Axum)"
  - "extractor"
  - "extractors"
  - "Axum extractor"
domain: "Network Protocols, Clean Architecture, and REST Services"
tags:
  - glossary
---

# Extractor Pattern (Axum)

- **Definition**: A declarative pattern in the Axum web framework where route handler arguments specify what request data they require (e.g., `Path(id)`, `Query(filter)`, `Json(payload)`, `State(ctx)`).
- **Mechanical Reality**: Types implement the `FromRequest` or `FromRequestParts` traits. Axum executes extractor logic sequentially; if an extractor fails (e.g., invalid JSON payload or missing auth header), request processing terminates and returns an error response before reaching the handler body.
- **Architectural Context**: Guarantees type-safe request parsing, authorization checks, and dependency injection before executing business logic.
- **Curriculum Reference**: [[Chapter 7 - Production REST API Architecture with Axum|Chapter 7]].

Part of [[Master Systems Architecture Glossary]] → _Network Protocols, Clean Architecture, and REST Services_
