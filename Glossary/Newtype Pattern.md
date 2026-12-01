---
aliases:
  - "newtype"
  - "newtypes"
domain: "Domain Modeling and Idiomatic Design Patterns"
tags:
  - glossary
---

# Newtype Pattern

- **Definition**: An idiom where a primitive or foreign type is wrapped in a single-field tuple struct (e.g., `struct TenantId(Uuid);`).
- **Mechanical Reality**: Creates a distinct, strongly typed type at compile time with zero runtime memory overhead. The compiler strips the wrapper during compilation, emitting identical machine code to using the underlying type directly (`#[repr(transparent)]`).
- **Architectural Context**: Prevents primitive obsession bugs (e.g., accidentally swapping `tenant_id` and `sensor_id` strings) and bypasses the orphan rule to implement local traits on external types.
- **Curriculum Reference**: [[Chapter 4 - Cargo Workspaces, Multi-Crate Monorepos, and Domain Modeling|Chapter 4]], [[Chapter 7 - Production REST API Architecture with Axum|Chapter 7]], [[Chapter 8 - Relational Persistence with PostgreSQL and SQLx|Chapter 8]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
