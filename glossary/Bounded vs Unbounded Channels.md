---
aliases:
  - "Bounded vs Unbounded Channels (mpsc, oneshot, watch, broadcast)"
  - "bounded channel"
  - "unbounded channel"
  - "mpsc"
  - "oneshot"
  - "broadcast channel"
  - "watch channel"
description: "Message-passing primitives for communicating between concurrent tasks."
type: "glossary-term"
domain: "Concurrency Primitives and Asynchronous Runtime Mechanics"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
chapters:
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
  - "[[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]]"
  - "[[chapter_15_native_linux_desktop_gui_applications|Chapter 15]]"
prerequisites:
  - "[[Tokio Runtime]]"
  - "[[Marker Traits]]"
related:
  - "[[Cancellation Safety]]"
  - "[[Dead-Letter Queue]]"
tags:
  - "glossary"
---

# Bounded vs Unbounded Channels (`mpsc`, `oneshot`, `watch`, `broadcast`)

- **Definition**: Message-passing primitives for communicating between concurrent tasks.
    - `mpsc`: Multi-producer, single-consumer streaming queue.
    - `oneshot`: Single-producer, single-consumer channel transmitting a single value.
    - `watch`: Single-producer, multi-consumer channel retaining only the latest value.
    - `broadcast`: Multi-producer, multi-consumer channel where every receiver gets every message.
- **Mechanical Reality**: _Bounded channels_ maintain a fixed queue capacity. When the queue is full, calls to `.send().await` suspend the sending task, propagating _backpressure_. _Unbounded channels_ allocate memory continuously, introducing out-of-memory crash risks under sustained traffic spikes.
- **Architectural Context**: Bounded `mpsc` channels regulate data ingestion between Kafka network pollers and downstream database writers.
- **Curriculum Reference**: [[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]], [[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]], [[chapter_15_native_linux_desktop_gui_applications|Chapter 15]].

Part of [[Master Systems Architecture Glossary]] → _Concurrency Primitives and Asynchronous Runtime Mechanics_
