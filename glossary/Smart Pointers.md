---
aliases:
  - "Smart Pointers (Box, Rc, Arc, RefCell)"
  - "smart pointer"
  - "Box<T>"
  - "Rc<T>"
  - "Arc<T>"
  - "RefCell<T>"
domain: "Domain Modeling and Idiomatic Design Patterns"
tags:
  - glossary
---

# Smart Pointers (`Box`, `Rc`, `Arc`, `RefCell`)

- **Definition**: Data structures that act like pointers while offering additional capabilities, ownership semantics, and metadata.
    - `Box<T>`: Allocates a value of known size on the heap with single ownership.
    - `Rc<T>`: Single-threaded reference counting for shared read access.
    - `Arc<T>`: Atomic Reference Counting; thread-safe reference counting using atomic CPU instructions.
    - `RefCell<T>`: Provides dynamic, interior mutability checked at runtime rather than compile time.
- **Mechanical Reality**: `Arc<T>` stores two atomic counters (strong count and weak count) alongside the heap data. Incrementing or decrementing counts relies on lock-free CPU memory fences (`fetch_add`, `fetch_sub`).
- **Architectural Context**: `Arc` is used to share thread-safe database connection pools, configuration structs, and Axum application state across asynchronous Tokio worker tasks.
- **Curriculum Reference**: [[chapter_0_paradigm_shift|Chapter 0]], [[chapter_2_demystifying_the_borrow_checker|Chapter 2]], [[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]], [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
