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
- **Curriculum Reference**: [[Chapter 1 - Getting Started with Rust Development|Chapter 1]], [[Chapter 4 - Cargo Workspaces, Multi-Crate Monorepos, and Domain Modeling|Chapter 4]], [[Chapter 11 - Parsing and Interpreting the FEEL Protocol|Chapter 11]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
