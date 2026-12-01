---
aliases:
  - "Clippy and Clippy Lint Groups"
  - "Clippy lint groups"
  - "cargo clippy"
description: "The official Rust static analysis and linting engine, designed to catch common programming errors, performance anti-patterns, and stylistic non-idiomatic code."
type: "glossary-term"
domain: "Compilation, Cargo Toolchain, and Workspaces"
part: 0
part_title: "Foundational Overview and Systems Transition"
introduced_in: "[[chapter_0_paradigm_shift|Chapter 0]]"
chapters:
  - "[[chapter_0_paradigm_shift|Chapter 0]]"
  - "[[chapter_1_getting_started_with_rust_development|Chapter 1]]"
  - "[[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]]"
prerequisites: []
related:
  - "[[Cargo Workspace]]"
  - "[[Workspace Inheritance]]"
tags:
  - "glossary"
---

# Clippy and Clippy Lint Groups

- **Definition**: The official Rust static analysis and linting engine, designed to catch common programming errors, performance anti-patterns, and stylistic non-idiomatic code.
- **Mechanical Reality**: Operates directly on the compiler's Mid-level Intermediate Representation (MIR) and Abstract Syntax Tree (AST). Lint categories include `correctness`, `perf`, `suspicious`, `complexity`, and `style`.
- **Architectural Context**: Enforces automated code quality standards in CI/CD pipelines, preventing clone bloat, redundant allocations, and unsafe lock acquisitions before review.
- **Curriculum Reference**: [[chapter_0_paradigm_shift|Chapter 0]], [[chapter_1_getting_started_with_rust_development|Chapter 1]], [[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]].

Part of [[Master Systems Architecture Glossary]] → _Compilation, Cargo Toolchain, and Workspaces_
