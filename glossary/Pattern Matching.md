---
aliases:
  - "Exhaustiveness Checking and Pattern Matching (match)"
  - "exhaustiveness checking"
  - "exhaustive match"
description: "A control-flow construct that inspects values against structural patterns, enforced by a compiler guarantee that all possible input permutations are handled."
type: "glossary-term"
domain: "Domain Modeling and Idiomatic Design Patterns"
part: 1
part_title: "Core Language & Systems Memory Architecture"
introduced_in: "[[chapter_1_getting_started_with_rust_development|Chapter 1]]"
chapters:
  - "[[chapter_1_getting_started_with_rust_development|Chapter 1]]"
  - "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
  - "[[chapter_12_executing_decision_model_and_notation_dmn_decision_tables|Chapter 12]]"
prerequisites:
  - "[[Algebraic Data Types]]"
related:
  - "[[Tagged Unions]]"
  - "[[Option and Result]]"
tags:
  - "glossary"
---

# Exhaustiveness Checking and Pattern Matching (`match`)

- **Definition**: A control-flow construct that inspects values against structural patterns, enforced by a compiler guarantee that all possible input permutations are handled.
- **Mechanical Reality**: `match` compiles down to jump tables or optimized branch trees. If a developer adds a new variant to an enum without updating all corresponding `match` expressions, `rustc` refuses to compile, pinpointing the missing branch.
- **Architectural Context**: Guarantees that newly introduced protocol events, HTTP status codes, or hit policies are handled across all consumer modules without runtime failure.
- **Curriculum Reference**: [[chapter_1_getting_started_with_rust_development|Chapter 1]], [[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]], [[chapter_12_executing_decision_model_and_notation_dmn_decision_tables|Chapter 12]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
