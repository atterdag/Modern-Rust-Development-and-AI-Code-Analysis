---
aliases:
  - "Compile-Time SQL Verification (sqlx::query!)"
  - "sqlx::query!"
  - "query!"
description: "A feature of the SQLx database library that validates SQL query syntax, table names, and column types against a real database schema during cargo build."
type: "glossary-term"
domain: "Relational and Document Persistence"
part: 3
part_title: "Enterprise Backend Services, Persistence & Event Streaming"
introduced_in: "[[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]]"
chapters:
  - "[[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]]"
prerequisites:
  - "[[Option and Result]]"
related:
  - "[[SQLx Offline Mode]]"
  - "[[Newtype Pattern]]"
tags:
  - "glossary"
---

# Compile-Time SQL Verification (`sqlx::query!`)

- **Definition**: A feature of the SQLx database library that validates SQL query syntax, table names, and column types against a real database schema during `cargo build`.
- **Mechanical Reality**: The compiler connects to an active database (or inspects a cached `sqlx-data.json` schema metadata file) during compilation. It checks that query parameter types match database column definitions and generates typed mapping code automatically.
- **Architectural Context**: Eliminates runtime SQL syntax errors, schema drift, and column mismatches without introducing the abstraction penalties of heavy ORMs.
- **Curriculum Reference**: [[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]].

Part of [[Master Systems Architecture Glossary]] → _Relational and Document Persistence_
