---
aliases:
  - "cursor stream"
domain: "Relational and Document Persistence"
tags:
  - glossary
---

# Cursor Streaming

- **Definition**: An asynchronous iterator mechanism that fetches large result sets from a database in manageable, streaming network chunks rather than loading entire tables into RAM.
- **Mechanical Reality**: Implements the `futures::Stream` trait. Memory allocation remains constant relative to individual document size regardless of whether the query returns ten or ten million rows.
- **Architectural Context**: Prevents out-of-memory crashes when scanning historical sensor metrics or calculating compliance audit rollups.
- **Curriculum Reference**: [[Chapter 9 - Document Persistence with MongoDB|Chapter 9]].

Part of [[Master Systems Architecture Glossary]] → _Relational and Document Persistence_
