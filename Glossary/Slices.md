---
aliases:
  - "Slices (&[T] and &str)"
  - "slice"
  - "string slice"
  - "&str"
  - "&[T]"
domain: "Memory Representation, Ownership, and Lifetimes"
tags:
  - glossary
---

# Slices (`&[T]` and `&str`)

- **Definition**: Dynamically sized, non-owning views into a contiguous sequence of elements stored in memory. `&str` represents a borrowed view into valid UTF-8 text; `&[T]` represents a borrowed view into an array or vector buffer.
- **Mechanical Reality**: Slices are fat pointers consisting of two 64-bit words: an 8-byte pointer to the starting memory address and an 8-byte length representing the count of elements/bytes.
- **Architectural Context**: Slices allow parsers, stream processors, and network routers to partition and inspect memory buffers without triggering heap copies.
- **Curriculum Reference**: [[Chapter 0 - Paradigm Shift|Chapter 0]], [[Chapter 1 - Getting Started with Rust Development|Chapter 1]], [[Chapter 2 - Demystifying the Borrow Checker|Chapter 2]], [[Chapter 11 - Parsing and Interpreting the FEEL Protocol|Chapter 11]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
