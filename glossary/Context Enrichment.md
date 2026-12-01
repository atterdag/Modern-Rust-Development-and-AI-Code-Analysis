---
aliases:
  - "Context Enrichment (with_context)"
  - "with_context"
  - "error context"
domain: "Error Architecture, Diagnostics, and Handling"
tags:
  - glossary
---

# Context Enrichment (`with_context`)

- **Definition**: The technique of attaching dynamic operational information to an error as it propagates up the call stack.
- **Mechanical Reality**: Lazily evaluated via closures (`.with_context(|| format!("failed loading {}", path))`) so string allocations occur only if an error actually happens.
- **Architectural Context**: Transforms unhelpful system errors (e.g., "Connection refused") into actionable operational diagnostics (e.g., "Failed connecting to PostgreSQL replica at 10.0.4.12:5432 while validating tenant 42").
- **Curriculum Reference**: [[chapter_3_traits,_generics,_and_industrial_error_architecture|Chapter 3]], [[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]].

Part of [[Master Systems Architecture Glossary]] → _Error Architecture, Diagnostics, and Handling_
