---
aliases:
  - "Executable Documentation Tests (doc-tests)"
  - "doc-test"
  - "doctest"
  - "doctests"
  - "documentation tests"
description: "Code examples embedded within Rust documentation comments (///) that are extracted and compiled into standalone test binaries during cargo test."
type: "glossary-term"
domain: "Architectural Introspection and Living Documentation"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]]"
chapters:
  - "[[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]]"
prerequisites: []
related:
  - "[[Compile-Fail Assertions]]"
  - "[[Living Documentation]]"
tags:
  - "glossary"
---

# Executable Documentation Tests (`doc-tests`)

- **Definition**: Code examples embedded within Rust documentation comments (`///`) that are extracted and compiled into standalone test binaries during `cargo test`.
- **Mechanical Reality**: Cargo compiles each doc-test block as a separate test executable. If code refactoring breaks the API shown in documentation, `cargo test` fails.
- **Architectural Context**: Guarantees that public library guides, developer onboarding documentation, and interface examples remain permanently accurate.
- **Curriculum Reference**: [[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]].

Part of [[Master Systems Architecture Glossary]] → _Architectural Introspection and Living Documentation_
