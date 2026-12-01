---
aliases:
  - "Linux PID 1 and Zombie Process Reaping"
  - "PID 1"
  - "zombie process"
  - "zombie processes"
  - "zombie reaping"
description: "The responsibilities of the root process running inside a Linux container namespace."
type: "glossary-term"
domain: "User Interfaces, Native Desktop, WebAssembly, and Production Deployment"
part: 6
part_title: "Hardened Packaging, Containerization & Production Operations"
introduced_in: "[[chapter_16_hardened_containers_and_distroless_deployments|Chapter 16]]"
chapters:
  - "[[chapter_16_hardened_containers_and_distroless_deployments|Chapter 16]]"
prerequisites:
  - "[[Distroless Container Images]]"
related:
  - "[[Tokio Runtime]]"
  - "[[Cancellation Safety]]"
tags:
  - "glossary"
---

# Linux PID 1 and Zombie Process Reaping

- **Definition**: The responsibilities of the root process running inside a Linux container namespace.
- **Mechanical Reality**: Process ID 1 is responsible for initializing system services and "reaping" orphaned zombie processes (`defunct`). If PID 1 does not install explicit POSIX signal handlers (`SIGTERM`, `SIGINT`), the Linux kernel does not apply default termination behaviors, causing containers to hang during orchestration shutdowns.
- **Architectural Context**: Rust applications running as container entry points use Tokio signal listeners to handle graceful connection draining within Kubernetes shutdown timeouts.
- **Curriculum Reference**: [[chapter_16_hardened_containers_and_distroless_deployments|Chapter 16]].

Part of [[Master Systems Architecture Glossary]] → _User Interfaces, Native Desktop, WebAssembly, and Production Deployment_
