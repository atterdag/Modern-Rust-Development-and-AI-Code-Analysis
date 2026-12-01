---
aliases:
  - "zero-copy"
  - "zero copy"
description: "A software architecture designed so data payloads are parsed, routed, and transformed using borrowed references to the original ingestion buffer, eliminating intermediate memory copies or allocations."
type: "glossary-term"
domain: "Memory Representation, Ownership, and Lifetimes"
part: 1
part_title: "Core Language & Systems Memory Architecture"
introduced_in: "[[chapter_2_demystifying_the_borrow_checker|Chapter 2]]"
chapters:
  - "[[chapter_2_demystifying_the_borrow_checker|Chapter 2]]"
  - "[[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]]"
  - "[[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]]"
prerequisites:
  - "[[Lifetimes]]"
  - "[[Slices]]"
related:
  - "[[Borrowing and References]]"
  - "[[Parser Combinators]]"
tags:
  - "glossary"
---

# Zero-Copy Architecture

- **Definition**: A software architecture designed so data payloads are parsed, routed, and transformed using borrowed references to the original ingestion buffer, eliminating intermediate memory copies or allocations.
- **Mechanical Reality**: The system maps network packets, memory-mapped files (`mmap`), or Kafka byte streams directly into typed memory views (`&'a str`, `&'a [u8]`). Allocations occur strictly when persisting aggregated or transformed results.
- **Architectural Context**: Powers high-throughput parsing engines, network proxies, and our `feel-engine` evaluator, achieving microsecond-level response times.
- **Curriculum Reference**: [[chapter_2_demystifying_the_borrow_checker|Chapter 2]], [[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]], [[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
