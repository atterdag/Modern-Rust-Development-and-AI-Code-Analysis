---
aliases:
  - "Abstract Syntax Tree (AST) Introspection (syn and quote)"
  - "AST"
  - "syn"
  - "quote crate"
  - "AST introspection"
domain: "Architectural Introspection and Living Documentation"
tags:
  - glossary
---

# Abstract Syntax Tree (AST) Introspection (`syn` and `quote`)

- **Definition**: The programmatic inspection and generation of Rust syntax trees during compilation via procedural macros.
    - `syn`: Parses raw Rust token streams into strongly typed AST data structures.
    - `quote`: Converts Rust AST data structures back into executable token streams.
- **Mechanical Reality**: Executes during the compilation phase prior to type checking. Inspects struct fields, attributes, and method signatures without runtime overhead.
- **Architectural Context**: Powers compile-time architectural verification tools (`arch-verifier`), SQL query verification (`sqlx::query!`), and automated serialization derivation (`serde`).
- **Curriculum Reference**: [[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]], [[chapter_13_architectural_compliance_and_automated_solution_verification|Chapter 13]].

Part of [[Master Systems Architecture Glossary]] → _Architectural Introspection and Living Documentation_
