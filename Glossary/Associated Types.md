---
aliases:
  - "associated type"
domain: "Type System, Traits, and Polymorphism"
tags:
  - glossary
---

# Associated Types

- **Definition**: Type aliases declared within a trait definition that allow implementors to specify concrete input or output types associated with that implementation.
- **Mechanical Reality**: Replaces generic parameter explosion (`trait Iterator<Item>` vs `trait Iterator { type Item; }`). An implementation block specifies exactly one associated type, eliminating ambiguity during type inference.
- **Architectural Context**: Used in foundational abstractions like `std::iter::Iterator`, `tower::Service`, and custom stream decoders.
- **Curriculum Reference**: [[Chapter 3 - Traits, Generics, and Industrial Error Architecture|Chapter 3]], [[Chapter 7 - Production REST API Architecture with Axum|Chapter 7]].

Part of [[Master Systems Architecture Glossary]] → _Type System, Traits, and Polymorphism_
