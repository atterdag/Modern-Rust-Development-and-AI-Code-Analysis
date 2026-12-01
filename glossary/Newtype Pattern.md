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
- **Curriculum Reference**: [[chapter_4_cargo_workspaces,_multi-crate_monorepos,_and_domain_modeling|Chapter 4]], [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]], [[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
