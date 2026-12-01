---
aliases:
  - "Clippy and Clippy Lint Groups"
  - "Clippy lint groups"
  - "cargo clippy"
domain: "Compilation, Cargo Toolchain, and Workspaces"
tags:
  - glossary
---

# Clippy and Clippy Lint Groups

- **Definition**: The official Rust static analysis and linting engine, designed to catch common programming errors, performance anti-patterns, and stylistic non-idiomatic code.
- **Mechanical Reality**: Operates directly on the compiler's Mid-level Intermediate Representation (MIR) and Abstract Syntax Tree (AST). Lint categories include `correctness`, `perf`, `suspicious`, `complexity`, and `style`.
- **Architectural Context**: Enforces automated code quality standards in CI/CD pipelines, preventing clone bloat, redundant allocations, and unsafe lock acquisitions before review.
- **Curriculum Reference**: [[Chapter 0 - Paradigm Shift|Chapter 0]], [[Chapter 1 - Getting Started with Rust Development|Chapter 1]], [[Chapter 6 - Architectural Introspection and Living Documentation from Code|Chapter 6]].

Part of [[Master Systems Architecture Glossary]] → _Compilation, Cargo Toolchain, and Workspaces_
