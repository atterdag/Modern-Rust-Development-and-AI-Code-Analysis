---
aliases: []
domain: "Memory Representation, Ownership, and Lifetimes"
tags:
  - glossary
---

# Copy Trait

- **Definition**: A marker trait signaling that a type's values can be duplicated through an implicit bitwise stack copy (`memcpy`) without invalidating the source binding.
- **Mechanical Reality**: Restricted to types where every constituent member resides entirely on the stack and implements `Copy` (e.g., primitive integers, floats, booleans, fixed-size arrays of `Copy` types, raw pointers). Types implementing `Drop` cannot implement `Copy` because an implicit shallow duplicate would result in a double-free when dropped.
- **Architectural Context**: Enables ergonomic, pass-by-value semantics for scalar identifiers, status codes, and timestamps without heap allocation or move overhead.
- **Curriculum Reference**: [[Chapter 0 - Paradigm Shift|Chapter 0]], [[Chapter 1 - Getting Started with Rust Development|Chapter 1]], [[Chapter 2 - Demystifying the Borrow Checker|Chapter 2]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
