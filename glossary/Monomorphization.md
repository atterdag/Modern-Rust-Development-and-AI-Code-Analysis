---
aliases:
  - "Monomorphization (Static Dispatch)"
  - "static dispatch"
  - "monomorphized"
description: "The compile-time process where the compiler generates specialized, distinct machine code for every concrete type used with a generic function or struct."
type: "glossary-term"
domain: "Type System, Traits, and Polymorphism"
part: 1
part_title: "Core Language & Systems Memory Architecture"
introduced_in: "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
chapters:
  - "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
  - "[[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]]"
prerequisites:
  - "[[Trait Bounds]]"
related:
  - "[[Trait Objects]]"
tags:
  - "glossary"
---

# Monomorphization (Static Dispatch)

- **Definition**: The compile-time process where the compiler generates specialized, distinct machine code for every concrete type used with a generic function or struct.
- **Mechanical Reality**: The compiler replaces generic parameters with concrete types, calculates exact struct layouts, and inlines method calls. There is zero runtime dispatch overhead, but binary size may increase ("code bloat").
- **Architectural Context**: Maximizes raw execution performance for inner compute loops, parser combinators, and mathematical evaluation routines.
- **Curriculum Reference**: [[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]], [[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]].

Part of [[Master Systems Architecture Glossary]] → _Type System, Traits, and Polymorphism_
