---
aliases:
  - "poisoned lock"
  - "poisoned mutex"
description: "A safety condition where a thread panics while holding an exclusive lock on a std::sync::Mutex or RwLock, leaving the guarded data in a potentially inconsistent state."
type: "glossary-term"
domain: "Error Architecture, Diagnostics, and Handling"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
chapters:
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
prerequisites:
  - "[[Interior Mutability]]"
  - "[[Smart Pointers]]"
related:
  - "[[Marker Traits]]"
tags:
  - "glossary"
---

# Lock Poisoning

- **Definition**: A safety condition where a thread panics while holding an exclusive lock on a `std::sync::Mutex` or `RwLock`, leaving the guarded data in a potentially inconsistent state.
- **Mechanical Reality**: The lock flag is permanently marked as poisoned. Subsequent calls to `.lock()` return an `Err(PoisonError)`, alerting callers that an invariant may have been violated. Callers can inspect the data or recover using `.into_inner()`.
- **Architectural Context**: Protects multi-threaded background workers from silently operating on corrupted in-memory state after an unexpected task panic.
- **Curriculum Reference**: [[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]].

Part of [[Master Systems Architecture Glossary]] → _Error Architecture, Diagnostics, and Handling_
