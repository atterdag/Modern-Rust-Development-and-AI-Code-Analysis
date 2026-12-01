---
aliases:
  - "Question Mark Operator (?)"
  - "? operator"
  - "try operator"
description: "A monadic syntactic operator placed after expressions returning Result or Option to perform early return on failure."
type: "glossary-term"
domain: "Domain Modeling and Idiomatic Design Patterns"
part: 1
part_title: "Core Language & Systems Memory Architecture"
introduced_in: "[[chapter_1_getting_started_with_rust_development|Chapter 1]]"
chapters:
  - "[[chapter_1_getting_started_with_rust_development|Chapter 1]]"
  - "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
prerequisites:
  - "[[Option and Result]]"
related:
  - "[[Context Enrichment]]"
  - "[[thiserror]]"
  - "[[anyhow]]"
tags:
  - "glossary"
---

# Question Mark Operator (`?`)

- **Definition**: A monadic syntactic operator placed after expressions returning `Result` or `Option` to perform early return on failure.
- **Mechanical Reality**: For `Result<T, E>`, if the value is `Ok(val)`, it extracts `val`; if `Err(err)`, it returns `Err(From::from(err))` immediately from the enclosing function. It automatically performs type conversion via the standard library `From` trait.
- **Architectural Context**: Streamlines error propagation pipelines across application layers without deeply nested `if/else` or verbose `match` blocks.
- **Curriculum Reference**: [[chapter_1_getting_started_with_rust_development|Chapter 1]], [[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]], [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
