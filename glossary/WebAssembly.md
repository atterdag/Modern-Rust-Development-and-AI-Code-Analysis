---
aliases:
  - "WebAssembly (WASM) & wasm32-unknown-unknown"
  - "WASM"
  - "wasm32-unknown-unknown"
description: "A portable, low-level binary instruction format that executes at near-native speed within modern web browsers and sandboxed runtimes."
type: "glossary-term"
domain: "User Interfaces, Native Desktop, WebAssembly, and Production Deployment"
part: 5
part_title: "Web Frontends & Native Linux Desktop Applications"
introduced_in: "[[chapter_14_modern_web_frontends_with_rust_and_webassembly|Chapter 14]]"
chapters:
  - "[[chapter_14_modern_web_frontends_with_rust_and_webassembly|Chapter 14]]"
prerequisites:
  - "[[Target Triples and Static Compilation]]"
related:
  - "[[wasm-bindgen]]"
  - "[[Server-Side Rendering]]"
tags:
  - "glossary"
---

# WebAssembly (WASM) & `wasm32-unknown-unknown`

- **Definition**: A portable, low-level binary instruction format that executes at near-native speed within modern web browsers and sandboxed runtimes.
- **Mechanical Reality**: The Rust compiler targets `wasm32-unknown-unknown`, compiling code down to `.wasm` bytecode. Execution runs inside an isolated linear memory buffer without direct access to the host OS filesystem or kernel threads.
- **Architectural Context**: Allows compiling our `feel-engine` and domain types directly into client browsers for zero-latency rule validation without server round-trips.
- **Curriculum Reference**: [[chapter_14_modern_web_frontends_with_rust_and_webassembly|Chapter 14]].

Part of [[Master Systems Architecture Glossary]] → _User Interfaces, Native Desktop, WebAssembly, and Production Deployment_
