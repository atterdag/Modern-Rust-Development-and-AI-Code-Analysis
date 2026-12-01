---
aliases:
  - "WebAssembly (WASM) & wasm32-unknown-unknown"
  - "WASM"
  - "wasm32-unknown-unknown"
domain: "User Interfaces, Native Desktop, WebAssembly, and Production Deployment"
tags:
  - glossary
---

# WebAssembly (WASM) & `wasm32-unknown-unknown`

- **Definition**: A portable, low-level binary instruction format that executes at near-native speed within modern web browsers and sandboxed runtimes.
- **Mechanical Reality**: The Rust compiler targets `wasm32-unknown-unknown`, compiling code down to `.wasm` bytecode. Execution runs inside an isolated linear memory buffer without direct access to the host OS filesystem or kernel threads.
- **Architectural Context**: Allows compiling our `feel-engine` and domain types directly into client browsers for zero-latency rule validation without server round-trips.
- **Curriculum Reference**: [[Chapter 14 - Modern Web Frontends with Rust and WebAssembly|Chapter 14]].

Part of [[Master Systems Architecture Glossary]] → _User Interfaces, Native Desktop, WebAssembly, and Production Deployment_
