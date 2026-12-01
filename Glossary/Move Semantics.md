---
aliases:
  - "moved value"
domain: "Memory Representation, Ownership, and Lifetimes"
tags:
  - glossary
---

# Move Semantics

- **Definition**: The compile-time transfer of ownership from one identifier or storage slot to another. When a binding is passed by value into a function or assigned to a new variable, the destination assumes exclusive ownership of the underlying allocation, and the source binding becomes unreadable.
- **Mechanical Reality**: Performed via a bitwise memory copy (`memcpy`) of the stack-allocated header. No heap reallocations or deep data copies occur. The compiler marks the source variable as uninitialized in its internal Move Path table.
- **Architectural Context**: Used extensively in message queues, channel senders, and state machine transitions where exclusive resource handover is mandatory.
- **Curriculum Reference**: [[Chapter 2 - Demystifying the Borrow Checker|Chapter 2]], [[Chapter 4 - Cargo Workspaces, Multi-Crate Monorepos, and Domain Modeling|Chapter 4]], [[Chapter 5 - Concurrency Foundations and Asynchronous Runtime Mechanics|Chapter 5]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
