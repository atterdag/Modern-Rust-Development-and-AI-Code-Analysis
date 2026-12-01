---
aliases:
  - "Path Patching ([patch.crates-io])"
  - "patch.crates-io"
  - "[patch.crates-io]"
domain: "Compilation, Cargo Toolchain, and Workspaces"
tags:
  - glossary
---

# Path Patching (`[patch.crates-io]`)

- **Definition**: A Cargo manifest directive that redirects external dependency lookups to local disk directories or internal Git repositories.
- **Mechanical Reality**: During dependency resolution, Cargo overrides the registry package index with the local source tree, rebuilding dependent crates against local code modifications without requiring temporary registry publishes.
- **Architectural Context**: Accelerates multi-repo integration, debugging of upstream open-source crates, and local verification of shared corporate frameworks.
- **Curriculum Reference**: [[Chapter 4 - Cargo Workspaces, Multi-Crate Monorepos, and Domain Modeling|Chapter 4]].

Part of [[Master Systems Architecture Glossary]] → _Compilation, Cargo Toolchain, and Workspaces_
