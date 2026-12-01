---
aliases: []
domain: "Domain Modeling and Idiomatic Design Patterns"
tags:
  - glossary
---

# Interior Mutability

- **Definition**: A design pattern allowing data to be modified even when held through an immutable reference (`&T`).
- **Mechanical Reality**: Built upon `std::cell::UnsafeCell<T>`, the only legal mechanism in Rust to bypass the compiler's strict immutable aliasing rules. At runtime, wrappers like `Mutex<T>`, `RwLock<T>`, or `RefCell<T>` enforce exclusivity by locking threads or tracking borrow flags dynamically.
- **Architectural Context**: Enables thread-safe cache updates, mock test recorders, and state sharing within shared application services.
- **Curriculum Reference**: [[Chapter 5 - Concurrency Foundations and Asynchronous Runtime Mechanics|Chapter 5]], [[Chapter 7 - Production REST API Architecture with Axum|Chapter 7]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
