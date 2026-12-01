---
aliases:
  - "Resource Acquisition Is Initialization (RAII) and Drop"
  - "RAII"
  - "Resource Acquisition Is Initialization"
  - "Drop trait"
domain: "Memory Representation, Ownership, and Lifetimes"
tags:
  - glossary
---

# Resource Acquisition Is Initialization (RAII) and `Drop`

- **Definition**: A resource management pattern where resource lifecycles are directly tied to variable scope. When an owner variable exits scope, the compiler automatically invokes its destructor via the `Drop` trait.
- **Mechanical Reality**: During compilation, `rustc` inserts deterministic cleanup calls at the exact exit points of variable scopes (including normal returns, early `?` unwinds, and thread panics). No runtime cyclic garbage collection pauses occur.
- **Architectural Context**: Guarantees leak-free reclamation of POSIX file descriptors, socket connections, heap buffers, database pool checkouts, and telemetry spool files.
- **Curriculum Reference**: [[Chapter 0 - Paradigm Shift|Chapter 0]], [[Chapter 2 - Demystifying the Borrow Checker|Chapter 2]], [[Chapter 8 - Relational Persistence with PostgreSQL and SQLx|Chapter 8]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
