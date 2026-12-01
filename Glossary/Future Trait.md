---
aliases: []
domain: "Concurrency Primitives and Asynchronous Runtime Mechanics"
tags:
  - glossary
---

# `Future` Trait

- **Definition**: The standard abstraction for asynchronous, non-blocking computation. A `Future` represents a value that may not have finished computing yet.
- **Mechanical Reality**: Rust futures are _poll-based_ and _lazy_—they do nothing unless polled via `fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output>`. This contrasts with JavaScript/Python promises, which begin executing eagerly upon creation.
- **Architectural Context**: The core building block of all non-blocking network I/O, database drivers, and timer primitives.
- **Curriculum Reference**: [[Chapter 5 - Concurrency Foundations and Asynchronous Runtime Mechanics|Chapter 5]], [[Chapter 7 - Production REST API Architecture with Axum|Chapter 7]].

Part of [[Master Systems Architecture Glossary]] → _Concurrency Primitives and Asynchronous Runtime Mechanics_
