---
aliases:
  - "thiserror Crate"
domain: "Error Architecture, Diagnostics, and Handling"
tags:
  - glossary
---

# `thiserror` Crate

- **Definition**: A standard ecosystem library providing derive macros (`#[derive(Error)]`) to construct strongly typed, domain-specific error enumerations for libraries and domain crates.
- **Mechanical Reality**: Generates compile-time implementations of `std::error::Error`, `Display`, and `From` without introducing runtime reflection or overhead.
- **Architectural Context**: Used in core domain crates (`feel-engine`, `domain`, `infra`) to export exhaustive, structured error variants that downstream callers can match on programmatically.
- **Curriculum Reference**: [[Chapter 3 - Traits, Generics, and Industrial Error Architecture|Chapter 3]], [[Chapter 7 - Production REST API Architecture with Axum|Chapter 7]], [[Chapter 11 - Parsing and Interpreting the FEEL Protocol|Chapter 11]].

Part of [[Master Systems Architecture Glossary]] → _Error Architecture, Diagnostics, and Handling_
