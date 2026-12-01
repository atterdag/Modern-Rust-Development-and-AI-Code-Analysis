---
aliases:
  - "Type-State Pattern (Compile-Time State Machines)"
  - "typestate"
  - "type-state"
  - "typestate pattern"
  - "compile-time state machine"
domain: "Domain Modeling and Idiomatic Design Patterns"
tags:
  - glossary
---

# Type-State Pattern (Compile-Time State Machines)

- **Definition**: An architectural pattern where each valid state of an entity is represented by a unique zero-sized type (ZST), and state transitions are modeled by consuming the old state by value and returning the new state.
- **Mechanical Reality**: Because ZSTs occupy zero bytes in the compiled binary, tracking state through generic type parameters (`TelemetryStream<Unverified>`, `TelemetryStream<Ingested>`) imposes zero memory or runtime performance cost.
- **Architectural Context**: Makes calling methods out of order (such as querying an unauthenticated connection or committing an unverified transaction) an impossible compile-time error.
- **Curriculum Reference**: [[chapter_4_cargo_workspaces,_multi-crate_monorepos,_and_domain_modeling|Chapter 4]], [[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
