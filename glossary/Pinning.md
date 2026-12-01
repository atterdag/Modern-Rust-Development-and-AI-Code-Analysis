---
aliases:
  - "Pinning and Pin<P>"
  - "Pin<P>"
description: "A wrapper type that prevents the value behind a pointer from being moved in physical memory."
type: "glossary-term"
domain: "Concurrency Primitives and Asynchronous Runtime Mechanics"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
chapters:
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
prerequisites:
  - "[[Move Semantics]]"
  - "[[Future Trait]]"
related:
  - "[[Marker Traits]]"
  - "[[Poll Enum]]"
tags:
  - "glossary"
---

# Pinning and `Pin<P>`

- **Definition**: A wrapper type that prevents the value behind a pointer from being moved in physical memory.
- **Mechanical Reality**: Async functions compile into internal state machines where local variables held across `.await` points are stored as fields within an anonymous compiler-generated struct. If a local reference points to another local variable within that same struct, moving the struct would invalidate the internal pointer. `Pin` statically enforces that self-referential state machines remain immobile in memory.
- **Architectural Context**: Required by asynchronous stream executors, custom poll loops, and low-level future transformations.
- **Curriculum Reference**: [[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]].

Part of [[Master Systems Architecture Glossary]] → _Concurrency Primitives and Asynchronous Runtime Mechanics_
