---
aliases:
  - "Extractor Pattern (Axum)"
  - "extractor"
  - "extractors"
  - "Axum extractor"
description: "A declarative pattern in the Axum web framework where route handler arguments specify what request data they require (e.g., Path(id), Query(filter), Json(payload), State(ctx))."
type: "glossary-term"
domain: "Network Protocols, Clean Architecture, and REST Services"
part: 3
part_title: "Enterprise Backend Services, Persistence & Event Streaming"
introduced_in: "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
chapters:
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
prerequisites:
  - "[[Traits]]"
  - "[[Trait Bounds]]"
related:
  - "[[Tower Service and Layer]]"
  - "[[Hexagonal Architecture]]"
tags:
  - "glossary"
---

# Extractor Pattern (Axum)

- **Definition**: A declarative pattern in the Axum web framework where route handler arguments specify what request data they require (e.g., `Path(id)`, `Query(filter)`, `Json(payload)`, `State(ctx)`).
- **Mechanical Reality**: Types implement the `FromRequest` or `FromRequestParts` traits. Axum executes extractor logic sequentially; if an extractor fails (e.g., invalid JSON payload or missing auth header), request processing terminates and returns an error response before reaching the handler body.
- **Architectural Context**: Guarantees type-safe request parsing, authorization checks, and dependency injection before executing business logic.
- **Curriculum Reference**: [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]].

Part of [[Master Systems Architecture Glossary]] → _Network Protocols, Clean Architecture, and REST Services_
