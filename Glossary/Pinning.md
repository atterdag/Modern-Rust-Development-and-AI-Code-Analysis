---
aliases:
  - "Pinning and Pin<P>"
  - "Pin<P>"
domain: "Concurrency Primitives and Asynchronous Runtime Mechanics"
tags:
  - glossary
---

# Pinning and `Pin<P>`

- **Definition**: A wrapper type that prevents the value behind a pointer from being moved in physical memory.
- **Mechanical Reality**: Async functions compile into internal state machines where local variables held across `.await` points are stored as fields within an anonymous compiler-generated struct. If a local reference points to another local variable within that same struct, moving the struct would invalidate the internal pointer. `Pin` statically enforces that self-referential state machines remain immobile in memory.
- **Architectural Context**: Required by asynchronous stream executors, custom poll loops, and low-level future transformations.
- **Curriculum Reference**: [[Chapter 5 - Concurrency Foundations and Asynchronous Runtime Mechanics|Chapter 5]].

Part of [[Master Systems Architecture Glossary]] → _Concurrency Primitives and Asynchronous Runtime Mechanics_
