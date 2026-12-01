---
aliases:
  - "Borrowing & References (&T and &mut T)"
  - "borrowing"
  - "shared reference"
  - "mutable reference"
  - "&T"
  - "&mut T"
domain: "Memory Representation, Ownership, and Lifetimes"
tags:
  - glossary
---

# Borrowing & References (`&T` and `&mut T`)

- **Definition**: A language mechanism allowing code to inspect or mutate data without taking ownership. `&T` denotes a shared, immutable reference; `&mut T` denotes an exclusive, mutable reference.
- **Mechanical Reality**: Under the hood, references compile directly to non-null machine pointers. The compiler statically enforces pointer validity without checking null flags at runtime.
- **Architectural Context**: Foundation of zero-copy read pipelines and deterministic in-place mutation across software boundaries.
- **Curriculum Reference**: [[Chapter 0 - Paradigm Shift|Chapter 0]], [[Chapter 1 - Getting Started with Rust Development|Chapter 1]], [[Chapter 2 - Demystifying the Borrow Checker|Chapter 2]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
