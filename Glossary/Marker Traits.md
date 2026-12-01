---
aliases:
  - "Marker Traits (Send, Sync, Unpin, Sized)"
  - "marker trait"
  - "auto trait"
  - "auto-traits"
  - "Send"
  - "Sync"
  - "Unpin"
  - "Sized"
domain: "Type System, Traits, and Polymorphism"
tags:
  - glossary
---

# Marker Traits (`Send`, `Sync`, `Unpin`, `Sized`)

- **Definition**: Auto-traits containing zero method definitions that provide compile-time capability assertions to the compiler.
- **Mechanical Reality**:
    - `Send`: Indicates ownership of a type can be transferred across thread boundaries safely.
    - `Sync`: Indicates references to a type (`&T`) can be shared safely across threads (`T: Sync` implies `&T: Send`).
    - `Unpin`: Indicates the type can be safely moved in memory after being pinned.
    - `Sized`: Indicates the type has a known, constant size at compile time (implemented by default for all types unless opted out via `?Sized`).
- **Architectural Context**: Underpins Rust’s "fearless concurrency" by causing compilation to fail if a thread-unsafe resource (e.g., `Rc<T>` or `*mut c_void`) attempts to cross thread boundaries in Tokio async tasks.
- **Curriculum Reference**: [[Chapter 4 - Cargo Workspaces, Multi-Crate Monorepos, and Domain Modeling|Chapter 4]], [[Chapter 5 - Concurrency Foundations and Asynchronous Runtime Mechanics|Chapter 5]], [[Chapter 14 - Modern Web Frontends with Rust and WebAssembly|Chapter 14]].

Part of [[Master Systems Architecture Glossary]] → _Type System, Traits, and Polymorphism_
