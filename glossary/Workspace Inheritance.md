---
aliases:
  - "Workspace Inheritance (workspace.dependencies and workspace.lints)"
  - "workspace.dependencies"
  - "workspace.lints"
description: "A Cargo mechanism allowing member crates to inherit dependency versions, metadata, and compiler lint rules directly from the root workspace manifest."
type: "glossary-term"
domain: "Compilation, Cargo Toolchain, and Workspaces"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
chapters:
  - "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
  - "[[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]]"
prerequisites:
  - "[[Cargo Workspace]]"
related:
  - "[[Clippy]]"
  - "[[Path Patching]]"
tags:
  - "glossary"
---

# Workspace Inheritance (`workspace.dependencies` and `workspace.lints`)

- **Definition**: A Cargo mechanism allowing member crates to inherit dependency versions, metadata, and compiler lint rules directly from the root workspace manifest.
- **Mechanical Reality**: Member crates declare dependencies as `{ workspace = true }`. Upgrading a crate version or adjusting a Clippy rule in the root manifest instantly propagates across all internal crates, eliminating version drift.
- **Architectural Context**: Critical for enterprise governance across large teams, guaranteeing that all services compile against identical cryptographic and network library versions.
- **Curriculum Reference**: [[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]], [[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]].

Part of [[Master Systems Architecture Glossary]] → _Compilation, Cargo Toolchain, and Workspaces_
