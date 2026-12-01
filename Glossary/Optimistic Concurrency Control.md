---
aliases:
  - "Optimistic Concurrency Control (OCC)"
  - "OCC"
  - "optimistic locking"
domain: "Relational and Document Persistence"
tags:
  - glossary
---

# Optimistic Concurrency Control (OCC)

- **Definition**: A concurrency control pattern where records are updated only if an internal version number or timestamp has not changed since the record was read.
- **Mechanical Reality**: Executes update statements conditioned on version matching (`WHERE id = $1 AND version = $2`). If the row count affected equals zero, another process modified the data concurrently, triggering an operational retry or conflict error.
- **Architectural Context**: Used in our MongoDB and PostgreSQL persistence adapters to prevent lost updates in distributed, multi-replica telemetry pipelines.
- **Curriculum Reference**: [[Chapter 9 - Document Persistence with MongoDB|Chapter 9]].

Part of [[Master Systems Architecture Glossary]] → _Relational and Document Persistence_
