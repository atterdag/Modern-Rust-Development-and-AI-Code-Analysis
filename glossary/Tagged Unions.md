---
aliases:
  - "Tagged Unions (Enums with Payloads)"
  - "tagged union"
  - "sum type"
  - "sum types"
domain: "Domain Modeling and Idiomatic Design Patterns"
tags:
  - glossary
---

# Tagged Unions (Enums with Payloads)

- **Definition**: An enumeration where each variant can encapsulate distinct, heterogeneous data payloads (scalars, tuples, or anonymous structs).
- **Mechanical Reality**: The compiler assigns an integer tag (discriminant) to identify the active variant. In memory, the layout equals the size of the largest variant plus alignment padding and the discriminant tag. Rust optimizes layouts via "null-pointer optimization" (e.g., `Option<Box<T>>` has the exact same size as a bare pointer).
- **Architectural Context**: Eliminates dynamic runtime type casting (`instanceof`, `type()`), powering AST nodes, network protocol frames, and domain event models.
- **Curriculum Reference**: [[chapter_1_getting_started_with_rust_development|Chapter 1]], [[chapter_4_cargo_workspaces,_multi-crate_monorepos,_and_domain_modeling|Chapter 4]], [[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
