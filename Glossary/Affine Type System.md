---
aliases:
  - "affine types"
  - "affine type"
domain: "Memory Representation, Ownership, and Lifetimes"
tags:
  - glossary
---

# Affine Type System

- **Definition**: A substructural type system where every bound variable may be used _at most once_. In Rust, values possess a single distinct owner, and assigning or passing a value by default transfers ownership (a "move"), permanently invalidating the source binding unless the type explicitly implements `Copy`.
- **Mechanical Reality**: Moving a heap-allocated resource (such as a `Vec<T>` or `String`) copies only the stack descriptor (a 24-byte fat pointer containing 8-byte pointer, 8-byte length, and 8-byte capacity on 64-bit platforms). The compiler tracks the validity of stack bindings statically via control-flow analysis. When an invalid binding is referenced, `rustc` rejects compilation with error `E0382`.
- **Architectural Context**: Prevents double-free defects, dangling pointers, and implicit deep heap copies across function calls without runtime reference counters.
- **Curriculum Reference**: [[Chapter 0 - Paradigm Shift|Chapter 0]], [[Chapter 1 - Getting Started with Rust Development|Chapter 1]], [[Chapter 2 - Demystifying the Borrow Checker|Chapter 2]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
