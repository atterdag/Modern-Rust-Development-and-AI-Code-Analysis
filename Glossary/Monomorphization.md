---
aliases:
  - "Monomorphization (Static Dispatch)"
  - "static dispatch"
  - "monomorphized"
domain: "Type System, Traits, and Polymorphism"
tags:
  - glossary
---

# Monomorphization (Static Dispatch)

- **Definition**: The compile-time process where the compiler generates specialized, distinct machine code for every concrete type used with a generic function or struct.
- **Mechanical Reality**: The compiler replaces generic parameters with concrete types, calculates exact struct layouts, and inlines method calls. There is zero runtime dispatch overhead, but binary size may increase ("code bloat").
- **Architectural Context**: Maximizes raw execution performance for inner compute loops, parser combinators, and mathematical evaluation routines.
- **Curriculum Reference**: [[Chapter 3 - Traits, Generics, and Industrial Error Architecture|Chapter 3]], [[Chapter 11 - Parsing and Interpreting the FEEL Protocol|Chapter 11]].

Part of [[Master Systems Architecture Glossary]] → _Type System, Traits, and Polymorphism_
