---
aliases:
  - "Workspace Inheritance (workspace.dependencies and workspace.lints)"
  - "workspace.dependencies"
  - "workspace.lints"
domain: "Compilation, Cargo Toolchain, and Workspaces"
tags:
  - glossary
---

# Workspace Inheritance (`workspace.dependencies` and `workspace.lints`)

- **Definition**: A Cargo mechanism allowing member crates to inherit dependency versions, metadata, and compiler lint rules directly from the root workspace manifest.
- **Mechanical Reality**: Member crates declare dependencies as `{ workspace = true }`. Upgrading a crate version or adjusting a Clippy rule in the root manifest instantly propagates across all internal crates, eliminating version drift.
- **Architectural Context**: Critical for enterprise governance across large teams, guaranteeing that all services compile against identical cryptographic and network library versions.
- **Curriculum Reference**: [[Chapter 4 - Cargo Workspaces, Multi-Crate Monorepos, and Domain Modeling|Chapter 4]], [[Chapter 6 - Architectural Introspection and Living Documentation from Code|Chapter 6]].

Part of [[Master Systems Architecture Glossary]] → _Compilation, Cargo Toolchain, and Workspaces_
