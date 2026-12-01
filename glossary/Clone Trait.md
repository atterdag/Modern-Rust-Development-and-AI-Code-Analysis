---
aliases: []
description: "A trait providing explicit, potentially expensive duplication of an entity through its .clone() method."
type: "glossary-term"
domain: "Memory Representation, Ownership, and Lifetimes"
part: 0
part_title: "Foundational Overview and Systems Transition"
introduced_in: "[[chapter_0_paradigm_shift|Chapter 0]]"
chapters:
  - "[[chapter_0_paradigm_shift|Chapter 0]]"
  - "[[chapter_2_demystifying_the_borrow_checker|Chapter 2]]"
  - "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
prerequisites:
  - "[[Move Semantics]]"
related:
  - "[[Copy Trait]]"
  - "[[Smart Pointers]]"
tags:
  - "glossary"
---

# Clone Trait

- **Definition**: A trait providing explicit, potentially expensive duplication of an entity through its `.clone()` method.
- **Mechanical Reality**: Unlike `Copy`, `Clone` can perform arbitrary heap allocations, deep pointer duplications, or reference counter increments (as in `Arc::clone`). Inserting `.clone()` across call sites creates runtime performance overhead by repeatedly triggering system memory allocators.
- **Architectural Context**: Used when distinct ownership of identical data is required across independent execution paths, but avoided in high-throughput zero-copy pipelines.
- **Curriculum Reference**: [[chapter_0_paradigm_shift|Chapter 0]], [[chapter_2_demystifying_the_borrow_checker|Chapter 2]], [[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
