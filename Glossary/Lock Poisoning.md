---
aliases:
  - "poisoned lock"
  - "poisoned mutex"
domain: "Error Architecture, Diagnostics, and Handling"
tags:
  - glossary
---

# Lock Poisoning

- **Definition**: A safety condition where a thread panics while holding an exclusive lock on a `std::sync::Mutex` or `RwLock`, leaving the guarded data in a potentially inconsistent state.
- **Mechanical Reality**: The lock flag is permanently marked as poisoned. Subsequent calls to `.lock()` return an `Err(PoisonError)`, alerting callers that an invariant may have been violated. Callers can inspect the data or recover using `.into_inner()`.
- **Architectural Context**: Protects multi-threaded background workers from silently operating on corrupted in-memory state after an unexpected task panic.
- **Curriculum Reference**: [[Chapter 5 - Concurrency Foundations and Asynchronous Runtime Mechanics|Chapter 5]].

Part of [[Master Systems Architecture Glossary]] → _Error Architecture, Diagnostics, and Handling_
