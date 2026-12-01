---
aliases:
  - "Offline Mode (sqlx-data.json)"
  - "sqlx-data.json"
  - "SQLX_OFFLINE"
  - "offline mode"
description: "A configuration mode allowing SQLx compile-time query verification to succeed in offline or isolated environments without live database connections."
type: "glossary-term"
domain: "Relational and Document Persistence"
part: 3
part_title: "Enterprise Backend Services, Persistence & Event Streaming"
introduced_in: "[[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]]"
chapters:
  - "[[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]]"
  - "[[chapter_16_hardened_containers_and_distroless_deployments|Chapter 16]]"
prerequisites:
  - "[[Compile-Time SQL Verification]]"
related:
  - "[[Multi-Stage Docker Builds]]"
tags:
  - "glossary"
---

# Offline Mode (`sqlx-data.json`)

- **Definition**: A configuration mode allowing SQLx compile-time query verification to succeed in offline or isolated environments without live database connections.
- **Mechanical Reality**: Schema metadata and query expectations are saved to a version-controlled JSON manifest (`cargo sqlx prepare`). The macro reads this manifest to validate queries during containerized CI/CD builds.
- **Architectural Context**: Enables fully air-gapped container compilation and deterministic CI verification.
- **Curriculum Reference**: [[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]], [[chapter_16_hardened_containers_and_distroless_deployments|Chapter 16]].

Part of [[Master Systems Architecture Glossary]] → _Relational and Document Persistence_
