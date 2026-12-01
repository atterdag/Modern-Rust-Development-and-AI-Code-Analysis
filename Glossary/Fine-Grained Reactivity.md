---
aliases:
  - "Fine-Grained Reactivity and Signals (Leptos)"
  - "fine-grained signals"
  - "Leptos signals"
domain: "User Interfaces, Native Desktop, WebAssembly, and Production Deployment"
tags:
  - glossary
---

# Fine-Grained Reactivity and Signals (Leptos)

- **Definition**: A frontend reactive paradigm where UI updates are triggered directly by individual state change nodes ("Signals") without diffing an intermediate Virtual DOM.
- **Mechanical Reality**: A `Signal` maintains a list of subscribing closures. When a signal value is updated (`write_signal.set(...)`), only the specific DOM nodes subscribed to that signal are modified in place, bypassing whole-tree reconciliations.
- **Architectural Context**: Enables high-frequency telemetry dashboard updates at 60 frames per second with minimal CPU and memory overhead.
- **Curriculum Reference**: [[Chapter 14 - Modern Web Frontends with Rust and WebAssembly|Chapter 14]].

Part of [[Master Systems Architecture Glossary]] → _User Interfaces, Native Desktop, WebAssembly, and Production Deployment_
