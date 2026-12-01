---
aliases:
  - "BSON (Binary JSON)"
  - "Binary JSON"
description: "A binary-encoded serialization format used by MongoDB for storing documents and executing remote procedural calls."
type: "glossary-term"
domain: "Relational and Document Persistence"
part: 3
part_title: "Enterprise Backend Services, Persistence & Event Streaming"
introduced_in: "[[chapter_9_document_persistence_with_mongodb|Chapter 9]]"
chapters:
  - "[[chapter_9_document_persistence_with_mongodb|Chapter 9]]"
prerequisites:
  - "[[Algebraic Data Types]]"
related:
  - "[[Cursor Streaming]]"
  - "[[Optimistic Concurrency Control]]"
tags:
  - "glossary"
---

# BSON (Binary JSON)

- **Definition**: A binary-encoded serialization format used by MongoDB for storing documents and executing remote procedural calls.
- **Mechanical Reality**: Extends traditional JSON with explicit data types (such as raw binary bytes, 64-bit integers, precise floating-point decimals, and UTC dates). Serialized directly from Rust domain structs using `serde`.
- **Architectural Context**: High-performance persistence format for polymorphic, semi-structured telemetry logs and DMN rule execution results.
- **Curriculum Reference**: [[chapter_9_document_persistence_with_mongodb|Chapter 9]].

Part of [[Master Systems Architecture Glossary]] → _Relational and Document Persistence_
