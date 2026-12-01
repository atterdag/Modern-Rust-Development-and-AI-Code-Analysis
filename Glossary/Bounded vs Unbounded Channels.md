---
aliases:
  - "Bounded vs Unbounded Channels (mpsc, oneshot, watch, broadcast)"
  - "bounded channel"
  - "unbounded channel"
  - "mpsc"
  - "oneshot"
  - "broadcast channel"
  - "watch channel"
domain: "Concurrency Primitives and Asynchronous Runtime Mechanics"
tags:
  - glossary
---

# Bounded vs Unbounded Channels (`mpsc`, `oneshot`, `watch`, `broadcast`)

- **Definition**: Message-passing primitives for communicating between concurrent tasks.
    - `mpsc`: Multi-producer, single-consumer streaming queue.
    - `oneshot`: Single-producer, single-consumer channel transmitting a single value.
    - `watch`: Single-producer, multi-consumer channel retaining only the latest value.
    - `broadcast`: Multi-producer, multi-consumer channel where every receiver gets every message.
- **Mechanical Reality**: _Bounded channels_ maintain a fixed queue capacity. When the queue is full, calls to `.send().await` suspend the sending task, propagating _backpressure_. _Unbounded channels_ allocate memory continuously, introducing out-of-memory crash risks under sustained traffic spikes.
- **Architectural Context**: Bounded `mpsc` channels regulate data ingestion between Kafka network pollers and downstream database writers.
- **Curriculum Reference**: [[Chapter 5 - Concurrency Foundations and Asynchronous Runtime Mechanics|Chapter 5]], [[Chapter 10 - Event-Driven Streaming with Apache Kafka|Chapter 10]], [[Chapter 15 - Native Linux Desktop GUI Applications|Chapter 15]].

Part of [[Master Systems Architecture Glossary]] → _Concurrency Primitives and Asynchronous Runtime Mechanics_
