---
aliases:
  - "BSON (Binary JSON)"
  - "Binary JSON"
domain: "Relational and Document Persistence"
tags:
  - glossary
---

# BSON (Binary JSON)

- **Definition**: A binary-encoded serialization format used by MongoDB for storing documents and executing remote procedural calls.
- **Mechanical Reality**: Extends traditional JSON with explicit data types (such as raw binary bytes, 64-bit integers, precise floating-point decimals, and UTC dates). Serialized directly from Rust domain structs using `serde`.
- **Architectural Context**: High-performance persistence format for polymorphic, semi-structured telemetry logs and DMN rule execution results.
- **Curriculum Reference**: [[Chapter 9 - Document Persistence with MongoDB|Chapter 9]].

Part of [[Master Systems Architecture Glossary]] → _Relational and Document Persistence_
