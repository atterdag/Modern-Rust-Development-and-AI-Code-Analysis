---
aliases:
  - "Option<T> and Result<T, E>"
  - "Option<T>"
  - "Result<T, E>"
description: "Core algebraic standard library enums replacing null/None pointers and unhandled runtime exceptions."
type: "glossary-term"
domain: "Domain Modeling and Idiomatic Design Patterns"
part: 0
part_title: "Foundational Overview and Systems Transition"
introduced_in: "[[chapter_0_paradigm_shift|Chapter 0]]"
chapters:
  - "[[chapter_0_paradigm_shift|Chapter 0]]"
  - "[[chapter_1_getting_started_with_rust_development|Chapter 1]]"
  - "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
prerequisites:
  - "[[Algebraic Data Types]]"
related:
  - "[[Question Mark Operator]]"
  - "[[Pattern Matching]]"
  - "[[Tagged Unions]]"
tags:
  - "glossary"
---

# `Option<T>` and `Result<T, E>`

- **Definition**: Core algebraic standard library enums replacing `null`/`None` pointers and unhandled runtime exceptions.
    - `Option<T>`: Represents presence (`Some(T)`) or absence (`None`).
    - `Result<T, E>`: Represents successful computation (`Ok(T)`) or recoverable failure (`Err(E)`).
- **Mechanical Reality**: Forcing callers to explicitly unwrap or match variants eliminates null-pointer dereference crashes (`NullPointerException`, `AttributeError`) and uncaught dynamic exceptions at compile time.
- **Architectural Context**: The universal data contracts for I/O operations, database queries, mathematical parsing, and state access.
- **Curriculum Reference**: [[chapter_0_paradigm_shift|Chapter 0]], [[chapter_1_getting_started_with_rust_development|Chapter 1]], [[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
