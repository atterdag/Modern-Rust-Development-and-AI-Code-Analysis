---
aliases:
  - "Offline Mode (sqlx-data.json)"
  - "sqlx-data.json"
  - "SQLX_OFFLINE"
  - "offline mode"
domain: "Relational and Document Persistence"
tags:
  - glossary
---

# Offline Mode (`sqlx-data.json`)

- **Definition**: A configuration mode allowing SQLx compile-time query verification to succeed in offline or isolated environments without live database connections.
- **Mechanical Reality**: Schema metadata and query expectations are saved to a version-controlled JSON manifest (`cargo sqlx prepare`). The macro reads this manifest to validate queries during containerized CI/CD builds.
- **Architectural Context**: Enables fully air-gapped container compilation and deterministic CI verification.
- **Curriculum Reference**: [[Chapter 8 - Relational Persistence with PostgreSQL and SQLx|Chapter 8]], [[Chapter 16 - Hardened Containers and Distroless Deployments|Chapter 16]].

Part of [[Master Systems Architecture Glossary]] → _Relational and Document Persistence_
