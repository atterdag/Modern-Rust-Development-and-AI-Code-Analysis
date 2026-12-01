---
aliases:
  - "Distroless and scratch Container Images"
  - "distroless"
  - "scratch image"
  - "FROM scratch"
domain: "User Interfaces, Native Desktop, WebAssembly, and Production Deployment"
tags:
  - glossary
---

# Distroless and `scratch` Container Images

- **Definition**: Ultra-minimal container images stripped of package managers, system shells (`/bin/sh`), core utilities (`curl`, `ls`), and dynamic libraries.
    - _Distroless_: Contains only runtime essentials (SSL certificates, timezone data, glibc).
    - _scratch_: A completely empty 0-byte filesystem root.
- **Mechanical Reality**: A statically linked Rust binary (`musl`) is copied directly into an empty image. Without shells or utilities present, the container attack surface is minimized, achieving zero Common Vulnerabilities and Exposures (CVEs).
- **Architectural Context**: Production standard for shipping mission-critical backend services and regulatory compliance processors.
- **Curriculum Reference**: [[Chapter 16 - Hardened Containers and Distroless Deployments|Chapter 16]].

Part of [[Master Systems Architecture Glossary]] → _User Interfaces, Native Desktop, WebAssembly, and Production Deployment_
