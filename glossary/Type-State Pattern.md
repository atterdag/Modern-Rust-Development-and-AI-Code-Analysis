---
aliases:
  - "Type-State Pattern (Compile-Time State Machines)"
  - "typestate"
  - "type-state"
  - "typestate pattern"
  - "compile-time state machine"
description: "An architectural pattern where each valid state of an entity is represented by a unique zero-sized type (ZST), and state transitions are modeled by consuming the old state by value and returning the new state."
type: "glossary-term"
domain: "Domain Modeling and Idiomatic Design Patterns"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
chapters:
  - "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
  - "[[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]]"
prerequisites:
  - "[[Move Semantics]]"
  - "[[Trait Bounds]]"
related:
  - "[[Newtype Pattern]]"
  - "[[Compile-Fail Assertions]]"
tags:
  - "glossary"
---

# Type-State Pattern (Compile-Time State Machines)

- **Definition**: An architectural pattern where each valid state of an entity is represented by a unique zero-sized type (ZST), and state transitions are modeled by consuming the old state by value and returning the new state.
- **Mechanical Reality**: Because ZSTs occupy zero bytes in the compiled binary, tracking state through generic type parameters (`TelemetryStream<Unverified>`, `TelemetryStream<Ingested>`) imposes zero memory or runtime performance cost.
- **Architectural Context**: Makes calling methods out of order (such as querying an unauthenticated connection or committing an unverified transaction) an impossible compile-time error.
- **Curriculum Reference**: [[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]], [[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
