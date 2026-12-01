---
aliases: []
description: "A compiler toolchain and library facilitating bidirectional, type-safe interoperability between WebAssembly memory and JavaScript/DOM APIs."
type: "glossary-term"
domain: "User Interfaces, Native Desktop, WebAssembly, and Production Deployment"
part: 5
part_title: "Web Frontends & Native Linux Desktop Applications"
introduced_in: "[[chapter_14_modern_web_frontends_with_rust_and_webassembly|Chapter 14]]"
chapters:
  - "[[chapter_14_modern_web_frontends_with_rust_and_webassembly|Chapter 14]]"
prerequisites:
  - "[[WebAssembly]]"
related:
  - "[[Fine-Grained Reactivity]]"
tags:
  - "glossary"
---

# `wasm-bindgen`

- **Definition**: A compiler toolchain and library facilitating bidirectional, type-safe interoperability between WebAssembly memory and JavaScript/DOM APIs.
- **Mechanical Reality**: Generates glue code translating JavaScript heap objects, strings, and DOM event callbacks into Rust pointers within the WebAssembly linear memory array.
- **Architectural Context**: Foundation of WebAssembly-based client UI frameworks, canvas renderers, and browser runtime adapters.
- **Curriculum Reference**: [[chapter_14_modern_web_frontends_with_rust_and_webassembly|Chapter 14]].

Part of [[Master Systems Architecture Glossary]] → _User Interfaces, Native Desktop, WebAssembly, and Production Deployment_
