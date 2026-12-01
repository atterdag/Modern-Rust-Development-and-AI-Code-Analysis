---
aliases:
  - "Question Mark Operator (?)"
  - "? operator"
  - "try operator"
domain: "Domain Modeling and Idiomatic Design Patterns"
tags:
  - glossary
---

# Question Mark Operator (`?`)

- **Definition**: A monadic syntactic operator placed after expressions returning `Result` or `Option` to perform early return on failure.
- **Mechanical Reality**: For `Result<T, E>`, if the value is `Ok(val)`, it extracts `val`; if `Err(err)`, it returns `Err(From::from(err))` immediately from the enclosing function. It automatically performs type conversion via the standard library `From` trait.
- **Architectural Context**: Streamlines error propagation pipelines across application layers without deeply nested `if/else` or verbose `match` blocks.
- **Curriculum Reference**: [[chapter_1_getting_started_with_rust_development|Chapter 1]], [[chapter_3_traits,_generics,_and_industrial_error_architecture|Chapter 3]], [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
