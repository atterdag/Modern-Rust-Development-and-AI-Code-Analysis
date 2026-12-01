---
aliases:
  - "thiserror Crate"
description: "A standard ecosystem library providing derive macros (#[derive(Error)]) to construct strongly typed, domain-specific error enumerations for libraries and domain crates."
type: "glossary-term"
domain: "Error Architecture, Diagnostics, and Handling"
part: 1
part_title: "Core Language & Systems Memory Architecture"
introduced_in: "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
chapters:
  - "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
  - "[[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]]"
prerequisites:
  - "[[Option and Result]]"
  - "[[Tagged Unions]]"
  - "[[Traits]]"
related:
  - "[[anyhow]]"
  - "[[Question Mark Operator]]"
tags:
  - "glossary"
---

# `thiserror` Crate

- **Definition**: A standard ecosystem library providing derive macros (`#[derive(Error)]`) to construct strongly typed, domain-specific error enumerations for libraries and domain crates.
- **Mechanical Reality**: Generates compile-time implementations of `std::error::Error`, `Display`, and `From` without introducing runtime reflection or overhead.
- **Architectural Context**: Used in core domain crates (`feel-engine`, `domain`, `infra`) to export exhaustive, structured error variants that downstream callers can match on programmatically.
- **Curriculum Reference**: [[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]], [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]], [[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]].

Part of [[Master Systems Architecture Glossary]] → _Error Architecture, Diagnostics, and Handling_
