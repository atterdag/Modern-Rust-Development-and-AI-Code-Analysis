---
aliases:
  - "Dynamically Sized Types (DST) and Fat Pointers"
  - "Dynamically Sized Types"
  - "dynamically sized type"
  - "DST"
  - "fat pointer"
  - "fat pointers"
domain: "Memory Representation, Ownership, and Lifetimes"
tags:
  - glossary
---

# Dynamically Sized Types (DST) and Fat Pointers

- **Definition**: Types whose memory footprint cannot be determined at compile time (e.g., `str`, `[T]`, `dyn Trait`). They cannot exist as bare values on the stack and must always be manipulated through a pointer (`&str`, `Box<[T]>`, `&dyn Trait`).
- **Mechanical Reality**: Pointers to DSTs are "fat pointers" (16 bytes on 64-bit systems). For slices, the fat pointer contains the base address and length. For trait objects (`dyn Trait`), it contains the data pointer and a pointer to the virtual method table (`vtable`).
- **Architectural Context**: Underpins dynamic trait dispatch, abstract interface design, and universal string slicing.
- **Curriculum Reference**: [[Chapter 3 - Traits, Generics, and Industrial Error Architecture|Chapter 3]], [[Chapter 7 - Production REST API Architecture with Axum|Chapter 7]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
