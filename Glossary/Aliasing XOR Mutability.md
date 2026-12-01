---
aliases:
  - "Aliasing XOR Mutability Invariant (E0502)"
  - "Aliasing XOR Mutability Invariant"
  - "E0502"
domain: "Memory Representation, Ownership, and Lifetimes"
tags:
  - glossary
---

# Aliasing XOR Mutability Invariant (`E0502`)

- **Definition**: The fundamental safety rule of Rust’s memory model: any value may have _either_ an arbitrary number of immutable references (`&T`) _or_ exactly one mutable reference (`&mut T`) alive within a given lexical or non-lexical lifetime span, but never both simultaneously.
- **Mechanical Reality**: Prevents _pointer aliasing bugs_ where a write operation through one reference invalidates or corrupts memory currently being read through another reference (e.g., iterator invalidation during a vector push). Violations trigger compiler error `E0502`.
- **Architectural Context**: Completely eliminates data races in multi-threaded code and pointer invalidation panics in high-concurrency ingestion loops.
- **Curriculum Reference**: [[Chapter 2 - Demystifying the Borrow Checker|Chapter 2]], [[Chapter 5 - Concurrency Foundations and Asynchronous Runtime Mechanics|Chapter 5]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
