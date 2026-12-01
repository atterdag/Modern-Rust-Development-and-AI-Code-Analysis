---
aliases:
  - "Fine-Grained Reactivity and Signals (Leptos)"
  - "fine-grained signals"
  - "Leptos signals"
description: "A frontend reactive paradigm where UI updates are triggered directly by individual state change nodes (\"Signals\") without diffing an intermediate Virtual DOM."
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
  - "[[Server-Side Rendering]]"
  - "[[wasm-bindgen]]"
tags:
  - "glossary"
---

# Fine-Grained Reactivity and Signals (Leptos)

- **Definition**: A frontend reactive paradigm where UI updates are triggered directly by individual state change nodes ("Signals") without diffing an intermediate Virtual DOM.
- **Mechanical Reality**: A `Signal` maintains a list of subscribing closures. When a signal value is updated (`write_signal.set(...)`), only the specific DOM nodes subscribed to that signal are modified in place, bypassing whole-tree reconciliations.
- **Architectural Context**: Enables high-frequency telemetry dashboard updates at 60 frames per second with minimal CPU and memory overhead.
- **Curriculum Reference**: [[chapter_14_modern_web_frontends_with_rust_and_webassembly|Chapter 14]].

Part of [[Master Systems Architecture Glossary]] → _User Interfaces, Native Desktop, WebAssembly, and Production Deployment_
