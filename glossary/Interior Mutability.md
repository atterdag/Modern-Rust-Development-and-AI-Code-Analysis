---
aliases: []
description: "A design pattern allowing data to be modified even when held through an immutable reference (&T)."
type: "glossary-term"
domain: "Domain Modeling and Idiomatic Design Patterns"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
chapters:
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
prerequisites:
  - "[[Aliasing XOR Mutability]]"
related:
  - "[[Smart Pointers]]"
  - "[[Lock Poisoning]]"
tags:
  - "glossary"
---

# Interior Mutability

- **Definition**: A design pattern allowing data to be modified even when held through an immutable reference (`&T`).
- **Mechanical Reality**: Built upon `std::cell::UnsafeCell<T>`, the only legal mechanism in Rust to bypass the compiler's strict immutable aliasing rules. At runtime, wrappers like `Mutex<T>`, `RwLock<T>`, or `RefCell<T>` enforce exclusivity by locking threads or tracking borrow flags dynamically.
- **Architectural Context**: Enables thread-safe cache updates, mock test recorders, and state sharing within shared application services.
- **Curriculum Reference**: [[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]], [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
