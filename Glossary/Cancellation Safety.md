---
aliases:
  - "cancellation safe"
  - "cancel-safe"
  - "cancel safety"
domain: "Concurrency Primitives and Asynchronous Runtime Mechanics"
tags:
  - glossary
---

# Cancellation Safety

- **Definition**: A property of an asynchronous operation indicating whether dropping its future midway through execution leaves the underlying system in a valid, consistent state.
- **Mechanical Reality**: In Rust, dropping a future cancels it immediately because its state machine is destroyed. If an async function performs a read from a socket, pauses at an `.await`, and is subsequently dropped by a `tokio::select!` timeout branch, any unbuffered bytes read prior to the pause are permanently lost.
- **Architectural Context**: Vital when designing timeout wrappers, transactional rollbacks, and Kafka consumer commit loops.
- **Curriculum Reference**: [[Chapter 5 - Concurrency Foundations and Asynchronous Runtime Mechanics|Chapter 5]], [[Chapter 10 - Event-Driven Streaming with Apache Kafka|Chapter 10]].

Part of [[Master Systems Architecture Glossary]] → _Concurrency Primitives and Asynchronous Runtime Mechanics_
