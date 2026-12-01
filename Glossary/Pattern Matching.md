---
aliases:
  - "Exhaustiveness Checking and Pattern Matching (match)"
  - "exhaustiveness checking"
  - "exhaustive match"
domain: "Domain Modeling and Idiomatic Design Patterns"
tags:
  - glossary
---

# Exhaustiveness Checking and Pattern Matching (`match`)

- **Definition**: A control-flow construct that inspects values against structural patterns, enforced by a compiler guarantee that all possible input permutations are handled.
- **Mechanical Reality**: `match` compiles down to jump tables or optimized branch trees. If a developer adds a new variant to an enum without updating all corresponding `match` expressions, `rustc` refuses to compile, pinpointing the missing branch.
- **Architectural Context**: Guarantees that newly introduced protocol events, HTTP status codes, or hit policies are handled across all consumer modules without runtime failure.
- **Curriculum Reference**: [[Chapter 1 - Getting Started with Rust Development|Chapter 1]], [[Chapter 3 - Traits, Generics, and Industrial Error Architecture|Chapter 3]], [[Chapter 12 - Executing Decision Model and Notation (DMN) Decision Tables|Chapter 12]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
