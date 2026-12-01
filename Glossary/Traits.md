---
aliases:
  - "trait"
domain: "Type System, Traits, and Polymorphism"
tags:
  - glossary
---

# Traits

- **Definition**: Abstract behavioral contracts defining a set of methods that concrete types must implement. Rust replaces object-oriented class inheritance with trait implementation blocks (`impl Trait for Type`).
- **Mechanical Reality**: Traits decouple interface from state. Types contain pure data fields; implementation blocks define the methods operating on that data.
- **Architectural Context**: Core building block of hexagonal architecture ports, serialization interfaces, and extensible stream processors.
- **Curriculum Reference**: [[Chapter 0 - Paradigm Shift|Chapter 0]], [[Chapter 3 - Traits, Generics, and Industrial Error Architecture|Chapter 3]], [[Chapter 7 - Production REST API Architecture with Axum|Chapter 7]], [[Chapter 8 - Relational Persistence with PostgreSQL and SQLx|Chapter 8]].

Part of [[Master Systems Architecture Glossary]] → _Type System, Traits, and Polymorphism_
