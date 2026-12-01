---
aliases:
  - "elision rules"
domain: "Memory Representation, Ownership, and Lifetimes"
tags:
  - glossary
---

# Lifetime Elision

- **Definition**: Standard compiler rules that automatically deduce lifetime annotations on functions when parameter and return signatures follow predictable, common borrowing patterns.
- **Mechanical Reality**: The compiler assigns an independent lifetime parameter to each elided input reference. If there is exactly one input reference, its lifetime is assigned to all elided output references. If `&self` or `&mut self` is present, the lifetime of `self` is assigned to all elided output references.
- **Architectural Context**: Simplifies API signatures by eliminating visual annotation boilerplate while preserving full static safety guarantees.
- **Curriculum Reference**: [[chapter_2_demystifying_the_borrow_checker|Chapter 2]], [[chapter_3_traits,_generics,_and_industrial_error_architecture|Chapter 3]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
