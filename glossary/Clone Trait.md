---
aliases: []
domain: "Memory Representation, Ownership, and Lifetimes"
tags:
  - glossary
---

# Clone Trait

- **Definition**: A trait providing explicit, potentially expensive duplication of an entity through its `.clone()` method.
- **Mechanical Reality**: Unlike `Copy`, `Clone` can perform arbitrary heap allocations, deep pointer duplications, or reference counter increments (as in `Arc::clone`). Inserting `.clone()` across call sites creates runtime performance overhead by repeatedly triggering system memory allocators.
- **Architectural Context**: Used when distinct ownership of identical data is required across independent execution paths, but avoided in high-throughput zero-copy pipelines.
- **Curriculum Reference**: [[chapter_0_paradigm_shift|Chapter 0]], [[chapter_2_demystifying_the_borrow_checker|Chapter 2]], [[chapter_3_traits,_generics,_and_industrial_error_architecture|Chapter 3]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
