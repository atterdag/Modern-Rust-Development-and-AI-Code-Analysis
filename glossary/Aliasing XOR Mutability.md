---
aliases:
  - "Aliasing XOR Mutability Invariant (E0502)"
  - "Aliasing XOR Mutability Invariant"
  - "E0502"
description: "The fundamental safety rule of Rust’s memory model: any value may have either an arbitrary number of immutable references (&T) or exactly one mutable reference (&mut T) alive within a given lexical or non-lexical lifetime span, but never both simultaneously."
type: "glossary-term"
domain: "Memory Representation, Ownership, and Lifetimes"
part: 1
part_title: "Core Language & Systems Memory Architecture"
introduced_in: "[[chapter_2_demystifying_the_borrow_checker|Chapter 2]]"
chapters:
  - "[[chapter_2_demystifying_the_borrow_checker|Chapter 2]]"
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
prerequisites:
  - "[[Borrowing and References]]"
related:
  - "[[Interior Mutability]]"
  - "[[Lifetimes]]"
  - "[[Marker Traits]]"
tags:
  - "glossary"
---

# Aliasing XOR Mutability Invariant (`E0502`)

- **Definition**: The fundamental safety rule of Rust’s memory model: any value may have _either_ an arbitrary number of immutable references (`&T`) _or_ exactly one mutable reference (`&mut T`) alive within a given lexical or non-lexical lifetime span, but never both simultaneously.
- **Mechanical Reality**: Prevents _pointer aliasing bugs_ where a write operation through one reference invalidates or corrupts memory currently being read through another reference (e.g., iterator invalidation during a vector push). Violations trigger compiler error `E0502`.
- **Architectural Context**: Completely eliminates data races in multi-threaded code and pointer invalidation panics in high-concurrency ingestion loops.
- **Curriculum Reference**: [[chapter_2_demystifying_the_borrow_checker|Chapter 2]], [[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
