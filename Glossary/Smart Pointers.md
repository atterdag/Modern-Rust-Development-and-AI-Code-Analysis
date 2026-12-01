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
- **Curriculum Reference**: [[Chapter 0 - Paradigm Shift|Chapter 0]], [[Chapter 2 - Demystifying the Borrow Checker|Chapter 2]], [[Chapter 5 - Concurrency Foundations and Asynchronous Runtime Mechanics|Chapter 5]], [[Chapter 7 - Production REST API Architecture with Axum|Chapter 7]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
