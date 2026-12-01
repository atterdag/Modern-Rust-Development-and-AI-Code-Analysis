---
aliases:
  - "newtype"
  - "newtypes"
description: "An idiom where a primitive or foreign type is wrapped in a single-field tuple struct (e.g., struct TenantId(Uuid);)."
type: "glossary-term"
domain: "Domain Modeling and Idiomatic Design Patterns"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
chapters:
  - "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
  - "[[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]]"
prerequisites:
  - "[[Algebraic Data Types]]"
related:
  - "[[Type-State Pattern]]"
  - "[[Orphan Rule]]"
tags:
  - "glossary"
---

# Newtype Pattern

- **Definition**: An idiom where a primitive or foreign type is wrapped in a single-field tuple struct (e.g., `struct TenantId(Uuid);`).
- **Mechanical Reality**: Creates a distinct, strongly typed type at compile time with zero runtime memory overhead. The compiler strips the wrapper during compilation, emitting identical machine code to using the underlying type directly (`#[repr(transparent)]`).
- **Architectural Context**: Prevents primitive obsession bugs (e.g., accidentally swapping `tenant_id` and `sensor_id` strings) and bypasses the orphan rule to implement local traits on external types.
- **Curriculum Reference**: [[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]], [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]], [[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
