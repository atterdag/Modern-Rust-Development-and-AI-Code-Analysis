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
- **Curriculum Reference**: [[Chapter 3 - Traits, Generics, and Industrial Error Architecture|Chapter 3]], [[Chapter 8 - Relational Persistence with PostgreSQL and SQLx|Chapter 8]].

Part of [[Master Systems Architecture Glossary]] → _Error Architecture, Diagnostics, and Handling_
