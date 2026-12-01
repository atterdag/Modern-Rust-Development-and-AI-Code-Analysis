---
aliases:
  - "cursor stream"
description: "An asynchronous iterator mechanism that fetches large result sets from a database in manageable, streaming network chunks rather than loading entire tables into RAM."
type: "glossary-term"
domain: "Relational and Document Persistence"
part: 3
part_title: "Enterprise Backend Services, Persistence & Event Streaming"
introduced_in: "[[chapter_9_document_persistence_with_mongodb|Chapter 9]]"
chapters:
  - "[[chapter_9_document_persistence_with_mongodb|Chapter 9]]"
prerequisites:
  - "[[Future Trait]]"
  - "[[BSON]]"
related:
  - "[[Bounded vs Unbounded Channels]]"
tags:
  - "glossary"
---

# Cursor Streaming

- **Definition**: An asynchronous iterator mechanism that fetches large result sets from a database in manageable, streaming network chunks rather than loading entire tables into RAM.
- **Mechanical Reality**: Implements the `futures::Stream` trait. Memory allocation remains constant relative to individual document size regardless of whether the query returns ten or ten million rows.
- **Architectural Context**: Prevents out-of-memory crashes when scanning historical sensor metrics or calculating compliance audit rollups.
- **Curriculum Reference**: [[chapter_9_document_persistence_with_mongodb|Chapter 9]].

Part of [[Master Systems Architecture Glossary]] → _Relational and Document Persistence_
