---
aliases:
  - "zero-copy"
  - "zero copy"
domain: "Memory Representation, Ownership, and Lifetimes"
tags:
  - glossary
---

# Zero-Copy Architecture

- **Definition**: A software architecture designed so data payloads are parsed, routed, and transformed using borrowed references to the original ingestion buffer, eliminating intermediate memory copies or allocations.
- **Mechanical Reality**: The system maps network packets, memory-mapped files (`mmap`), or Kafka byte streams directly into typed memory views (`&'a str`, `&'a [u8]`). Allocations occur strictly when persisting aggregated or transformed results.
- **Architectural Context**: Powers high-throughput parsing engines, network proxies, and our `feel-engine` evaluator, achieving microsecond-level response times.
- **Curriculum Reference**: [[Chapter 2 - Demystifying the Borrow Checker|Chapter 2]], [[Chapter 10 - Event-Driven Streaming with Apache Kafka|Chapter 10]], [[Chapter 11 - Parsing and Interpreting the FEEL Protocol|Chapter 11]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
