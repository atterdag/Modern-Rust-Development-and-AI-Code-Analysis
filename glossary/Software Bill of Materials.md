---
aliases:
  - "Software Bill of Materials (SBOM) and cargo-deny"
  - "SBOM"
  - "SBOMs"
  - "cargo-deny"
domain: "Architectural Introspection and Living Documentation"
tags:
  - glossary
---

# Software Bill of Materials (SBOM) and `cargo-deny`

- **Definition**: Automated dependency auditing tools that validate the entire software supply chain against corporate security, licensing, and freshness standards.
- **Mechanical Reality**: Analyzes `Cargo.lock` against the National Vulnerability Database (RustSec Advisory-DB), license classification tables, and duplicate dependency graphs.
- **Architectural Context**: Embedded in continuous integration pipelines to automatically block pull requests introducing security vulnerabilities or copyleft licenses.
- **Curriculum Reference**: [[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]], [[chapter_16_hardened_containers_and_distroless_deployments|Chapter 16]].

Part of [[Master Systems Architecture Glossary]] → _Architectural Introspection and Living Documentation_
