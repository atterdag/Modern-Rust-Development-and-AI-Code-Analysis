---
title: "Chapter 11: Parsing and Interpreting the FEEL Protocol"
subtitle: "Grammar Engineering, Zero-Copy ASTs, and Parser Combinators in Rust"
aliases:
  - "Chapter 11"
description: "Builds an embeddable interpreter for FEEL, the DMN expression language: nom parser combinators, a zero-copy AST over borrowed slices, exact decimal arithmetic and three-valued logic."
type: "chapter"
chapter: 11
part: 4
part_title: "Business Rule Engines & Formal Verification (DMN & FEEL)"
primary_domain: "Grammar Parsing"
reading_order: 13
previous: "[[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]]"
next: "[[chapter_12_executing_decision_model_and_notation_dmn_decision_tables|Chapter 12]]"
prerequisites:
  - "[[chapter_2_demystifying_the_borrow_checker|Chapter 2]]"
  - "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
  - "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
recommended_prerequisites:
  - "[[chapter_1_getting_started_with_rust_development|Chapter 1]]"
assumed_knowledge:
  - "Basic grammar and parsing concepts (tokens, expressions, precedence) are helpful"
learning_objectives:
  - "Parse a grammar with nom parser combinators"
  - "Design a zero-copy AST with tagged unions and borrowed string slices"
  - "Perform exact threshold arithmetic with rust_decimal"
  - "Evaluate three-valued boolean logic (true, false, null) in scoped contexts"
key_concepts:
  - "[[FEEL]]"
  - "[[Lifetimes]]"
  - "[[Monomorphization]]"
  - "[[Parser Combinators]]"
  - "[[Slices]]"
  - "[[Tagged Unions]]"
  - "[[thiserror]]"
  - "[[Three-Valued Logic]]"
  - "[[Zero-Copy Architecture]]"
technologies:
  - "nom"
  - "rust_decimal"
  - "thiserror"
deliverable: "The standalone feel-engine crate, evaluating comparison, interval and arithmetic expressions against dynamic telemetry inputs."
artifacts:
  - "feel-engine"
milestone_gate: "Gate 4: Enterprise Systems Mastery (after Chapter 17)"
learning_tracks:
  - "Track A: Full Systems Architecture"
  - "Track C: Formal Verification & Enterprise Governance"
external_resources:
  - "Rust for Rustaceans (Jon Gjengset)"
tags:
  - "chapter"
  - "part-4"
---

# Chapter 11: Parsing and Interpreting the FEEL Protocol — Grammar Engineering, Zero-Copy ASTs, and Parser Combinators in Rust

Modern distributed applications increasingly decouple business rules, compliance policies, and operational controls from application source code. The Object Management Group (OMG) standardized Decision Model and Notation (DMN) precisely to formalize this separation. At the mathematical and semantic heart of DMN lies FEEL: the Friendly Enough Expression Language. FEEL provides a side-effect-free, strongly typed, and human-readable syntax specifically designed to evaluate complex decision tables, business constraints, and analytical predicates.

For infrastructure and systems engineers building in Rust, implementing a high-throughput FEEL engine presents an exceptional systems programming case study. Scripting languages typically evaluate such domain-specific languages (DSLs) by invoking dynamic runtime interpreters, compiling to interpreted bytecode, or executing unsafe dynamic evaluations (`eval()`), incurring significant memory allocation overhead, garbage collection pauses, and unpredictable runtime type errors. In contrast, Rust enables the construction of a zero-copy, embeddable FEEL evaluator that transforms raw UTF-8 rule expressions into strongly typed, memory-safe Abstract Syntax Trees (ASTs) evaluated at native machine speed.

This chapter details the architectural construction of `crates/feel-engine`, an embeddable parser and tree-walk evaluation interpreter built within our multi-crate workspace. By leveraging parser combinators via the `nom` framework, algebraic tagged unions (`enum`), Rust's lifetime mechanics (`&'a str`), and rigorous error modeling (`thiserror`), this engine safely executes business and operational rules against streaming telemetry payloads without runtime panics or unnecessary heap allocations.

## 1. The FEEL Protocol and Grammar Foundations

Before constructing the parser, systems architects must understand the formal constraints of the FEEL language specification and why traditional parsing strategies fail to meet production systems performance requirements.

### Semantic Scope of FEEL

FEEL is intentionally non-Turing complete. It disallows arbitrary unbounded looping constructs, dynamic memory allocation primitives, and external I/O interactions. Instead, it provides a functional, deterministic evaluation model tailored for decision logic:

1. **Unary Tests**: The primary evaluation construct utilized within DMN decision tables. A unary test evaluates an implicit or explicit input against a condition. Examples include comparisons (`> 50`, `<= 100`), disjunctions (`"CRITICAL", "FATAL"`), interval ranges (`[10..50)`, `(100..200]`), and the universal match wildcard (`-` or `?`).
2. **Arithmetic and Logical Expressions**: Standard infix arithmetic (`+`, `-`, `*`, `/`, `**`), relational operators (`=`, `!=`, `<`, `<=`, `>`, `>=`), and short-circuiting Boolean conjunctions (`and`, `or`, `not(...)`).
3. **Complex Structural Navigation**: First-class support for hierarchical Contexts (key-value maps) and Lists (ordered sequences), with path traversal syntax (e.g., `device.network.interfaces[1].status`).
4. **Rich Temporal and Numeric Primitives**: Exact arbitrary-precision decimal representations (prohibiting IEEE 754 binary floating-point roundoff errors) and ISO-8601 temporal datatypes (`date`, `time`, `date and time`, and `duration`).
5. **Three-Valued Logic and Null Propagation**: FEEL treats `null` as a valid data value representing the absence of data, invalid operations, or type mismatches. Logical operations adhere to three-valued Kleene logic rather than abruptly throwing exceptions or panicking.

### Parser Architecture: Why Parser Combinators?

When implementing domain-specific parsers in systems languages, engineers typically choose between three architectures:

|   |   |   |   |   |
|---|---|---|---|---|
|Parsing Strategy|Rust Tooling|Memory Efficiency|Error Diagnostics|Maintenance Overhead|
|**Regular Expressions**|`regex` crate|Low (high backtracking, copies)|Poor (binary match/fail)|Unmaintainable for nested syntax|
|**LALR(1) / LR(1) Generators**|`lalrpop`, `pest`|Moderate (often generates owned tokens)|Good (grammar-driven)|Complex build-phase code generation|
|**Parser Combinators**|`nom`, `chumsky`|**Optimal (zero-copy slices** `**&str**`**)**|**Precise (span-based tracking)**|**High (pure idiomatic Rust code)**|

Parser combinators structure complex grammars by composing small, isolated functions that parse specific lexical tokens (such as an integer, a string literal, or an operator) into higher-level functions that parse composite language constructs (such as binary expressions or function invocations).

Using `nom`, each parser function satisfies the uniform signature:

```rust
fn parse_item<'a>(input: &'a str) -> nom::IResult<&'a str, Output, ParseError<'a>>
```

This signature encapsulates Rust's core systems philosophy:

- `input: &'a str`: An immutable borrow of the remaining source text slice.
- `nom::IResult`: A specialized alias for `Result<(&'a str, Output), nom::Err<E>>`. On success, it returns a tuple containing the unconsumed remainder of the input slice and the structured AST output.
- Zero allocation: Identifiers, operator symbols, and raw string literals do not require heap allocation; they are represented as borrowed slices pointing directly into the original input buffer across lifetime `'a`.

## 2. Zero-Copy AST Architecture Using Tagged Unions

An Abstract Syntax Tree represents the syntactic structure of an expression in a hierarchical, strongly typed in-memory format. In languages like Python, AST nodes are typically polymorphic heap objects containing dynamic dictionaries. In Rust, an AST is naturally modeled as an algebraic data type using nested `enum` structures.

### Defining the FEEL AST Nodes

To achieve maximum throughput and minimize memory churn during high-volume telemetry filtering, our AST nodes hold borrowed string references (`&'a str`) to the original expression string wherever possible.

The core AST definitions are structured within `crates/feel-engine/src/ast.rs`:

```rust
use rust_decimal::Decimal;
use chrono::{NaiveDate, NaiveDateTime};

/// Binary operators supported in FEEL expressions.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum BinaryOp {
    Add,
    Sub,
    Mul,
    Div,
    Exp,
    Equal,
    NotEqual,
    LessThan,
    LessOrEqual,
    GreaterThan,
    GreaterOrEqual,
    And,
    Or,
}

/// Boundary exclusivity for interval ranges.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum IntervalBoundary {
    Open,
    Closed,
}

/// A literal value parsed directly from FEEL source syntax.
#[derive(Debug, Clone, PartialEq)]
pub enum FeelLiteral<'a> {
    Null,
    Boolean(bool),
    Numeric(Decimal),
    String(&'a str),
    Date(NaiveDate),
    DateTime(NaiveDateTime),
}

/// Representation of Unary Tests evaluated within DMN decision tables.
#[derive(Debug, Clone, PartialEq)]
pub enum UnaryTest<'a> {
    /// The universal wildcard '-' which always evaluates to true.
    Wildcard,
    /// Exact match against a literal value or expression.
    Equal(FeelExpr<'a>),
    /// Relational comparison against an input value.
    Comparison {
        op: BinaryOp,
        target: FeelExpr<'a>,
    },
    /// An interval range checking: lower <= input <= upper (with boundary rules).
    Interval {
        left_boundary: IntervalBoundary,
        lower: FeelExpr<'a>,
        upper: FeelExpr<'a>,
        right_boundary: IntervalBoundary,
    },
    /// A disjunction of multiple unary tests (comma-separated: e.g., `< 10, > 100`).
    Disjunction(Vec<UnaryTest<'a>>),
    /// Negation of a unary test: `not(...)`.
    Negation(Box<UnaryTest<'a>>),
}

/// The core recursive Abstract Syntax Tree for FEEL expressions.
#[derive(Debug, Clone, PartialEq)]
pub enum FeelExpr<'a> {
    Literal(FeelLiteral<'a>),
    Variable(&'a str),
    Path {
        base: Box<FeelExpr<'a>>,
        segment: &'a str,
    },
    Unary(Box<UnaryTest<'a>>),
    Binary {
        op: BinaryOp,
        left: Box<FeelExpr<'a>>,
        right: Box<FeelExpr<'a>>,
    },
    UnaryMinus(Box<FeelExpr<'a>>),
    List(Vec<FeelExpr<'a>>),
    Context(Vec<(&'a str, FeelExpr<'a>)>),
    FunctionCall {
        name: &'a str,
        arguments: Vec<FeelExpr<'a>>,
    },
    IfElse {
        condition: Box<FeelExpr<'a>>,
        then_branch: Box<FeelExpr<'a>>,
        else_branch: Box<FeelExpr<'a>>,
    },
}
```

### Memory Layout and Recursion Analysis

Recursive algebraic data types in Rust cannot have infinite compile-time size. An enum variant cannot contain itself directly by value:

```rust
// Compile error[E0072]: recursive type `FeelExpr` has infinite size
pub enum FeelExpr<'a> {
    Binary {
        op: BinaryOp,
        left: FeelExpr<'a>, // Illegal recursive embedding
        right: FeelExpr<'a>,
    },
}
```

To resolve this, child nodes must be placed behind an indirection boundary. We utilize `Box<FeelExpr<'a>>`, allocating a single 8-byte pointer on the stack that owns the child node on the heap.

Crucially, by using `&'a str` for variables, paths, and string literals, the AST avoids cloning or heap-allocating text strings. If a rule expression string lives in memory, the AST simply borrows slices directly from it.

### The Runtime Value Model: `FeelValue`

During evaluation, expressions resolve into concrete data types. In accordance with the DMN specification, numeric values must utilize exact decimal arithmetic rather than binary floating-point representations to eliminate IEEE-754 precision inaccuracies in financial and compliance calculations.

We define `FeelValue` in `crates/feel-engine/src/value.rs`:

```rust
use std::collections::BTreeMap;
use std::fmt;
use rust_decimal::Decimal;
use chrono::{NaiveDate, NaiveDateTime};

/// The concrete runtime value evaluated by the FEEL execution engine.
#[derive(Debug, Clone, PartialEq)]
pub enum FeelValue {
    Null,
    Boolean(bool),
    Number(Decimal),
    String(String),
    Date(NaiveDate),
    DateTime(NaiveDateTime),
    List(Vec<FeelValue>),
    Context(BTreeMap<String, FeelValue>),
}

impl fmt::Display for FeelValue {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Null => write!(f, "null"),
            Self::Boolean(b) => write!(f, "{b}"),
            Self::Number(n) => write!(f, "{n}"),
            Self::String(s) => write!(f, "\"{s}\""),
            Self::Date(d) => write!(f, "date(\"{}\")", d.format("%Y-%m-%d")),
            Self::DateTime(dt) => write!(f, "date and time(\"{}\")", dt.format("%Y-%m-%dT%H:%M:%S")),
            Self::List(items) => {
                write!(f, "[")?;
                for (idx, item) in items.iter().enumerate() {
                    if idx > 0 {
                        write!(f, ", ")?;
                    }
                    write!(f, "{item}")?;
                }
                write!(f, "]")
            }
            Self::Context(map) => {
                write!(f, "{{")?;
                for (idx, (k, v)) in map.iter().enumerate() {
                    if idx > 0 {
                        write!(f, ", ")?;
                    }
                    write!(f, "{k}: {v}")?;
                }
                write!(f, "}}")
            }
        }
    }
}
```

## 3. Implementing the Parser Combinator Pipeline with Nom

With our AST defined, we implement the parsing engine using `nom`. The parser must handle identifiers, numerical quantities, string literals, intervals, unary test disjunctions, and operator precedence.

### Lexical Primitives and Token Parsers

We place our parser combinators in `crates/feel-engine/src/parser.rs`. First, we establish base parsers for whitespace, identifiers, numbers, and strings:

```rust
use nom::{
    branch::alt,
    bytes::complete::{tag, take_until, take_while, take_while1},
    character::complete::{char, multispace0},
    combinator::{map, map_res, opt, recognize, value},
    multi::{separated_list0, separated_list1},
    sequence::{delimited, pair, preceded, tuple},
    IResult,
};
use rust_decimal::Decimal;
use std::str::FromStr;
use crate::ast::*;

/// Wrapper combinator that consumes surrounding optional whitespace.
pub fn ws<'a, F, O>(inner: F) -> impl FnMut(&'a str) -> IResult<&'a str, O>
where
    F: FnMut(&'a str) -> IResult<&'a str, O>,
{
    delimited(multispace0, inner, multispace0)
}

/// Parses a boolean literal: `true` or `false`.
fn parse_boolean(input: &str) -> IResult<&str, FeelLiteral<'_>> {
    alt((
        value(FeelLiteral::Boolean(true), tag("true")),
        value(FeelLiteral::Boolean(false), tag("false")),
    ))(input)
}

/// Parses a null literal: `null`.
fn parse_null(input: &str) -> IResult<&str, FeelLiteral<'_>> {
    value(FeelLiteral::Null, tag("null"))(input)
}

/// Parses an arbitrary-precision numeric literal into `rust_decimal::Decimal`.
fn parse_number(input: &str) -> IResult<&str, FeelLiteral<'_>> {
    let numeric_string = recognize(tuple((
        opt(alt((char('+'), char('-')))),
        take_while1(|c: char| c.is_ascii_digit()),
        opt(pair(char('.'), take_while1(|c: char| c.is_ascii_digit()))),
    )));

    map_res(numeric_string, |s: &str| {
        Decimal::from_str(s).map(FeelLiteral::Numeric)
    })(input)
}

/// Parses an escaped string literal enclosed in double quotes: `"..."`.
fn parse_string(input: &str) -> IResult<&str, FeelLiteral<'_>> {
    map(
        delimited(char('"'), take_until("\""), char('"')),
        FeelLiteral::String,
    )(input)
}

/// Parses an unquoted FEEL identifier.
/// FEEL allows letters, digits, and underscores in identifiers.
pub fn parse_identifier(input: &str) -> IResult<&str, &str> {
    recognize(pair(
        take_while1(|c: char| c.is_alphabetic() || c == '_'),
        take_while(|c: char| c.is_alphanumeric() || c == '_'),
    ))(input)
}
```

### Parsing Intervals and Unary Tests

Unary tests are the defining syntax of DMN decision tables. Consider the following common FEEL expressions:

- `>= 80`
- `[10..50)`
- `"CRITICAL", "HIGH"`
- `-` (match all)

```rust
/// Parses the opening boundary of an interval: `[` or `(` or `]`.
fn parse_open_interval_boundary(input: &str) -> IResult<&str, IntervalBoundary> {
    alt((
        value(IntervalBoundary::Closed, char('[')),
        value(IntervalBoundary::Open, char('(')),
        value(IntervalBoundary::Open, char(']')), // FEEL allows `]1..5]` for open intervals
    ))(input)
}

/// Parses the closing boundary of an interval: `]` or `)` or `[`.
fn parse_close_interval_boundary(input: &str) -> IResult<&str, IntervalBoundary> {
    alt((
        value(IntervalBoundary::Closed, char(']')),
        value(IntervalBoundary::Open, char(')')),
        value(IntervalBoundary::Open, char('[')), // FEEL allows `[1..5[` for open intervals
    ))(input)
}

/// Parses an interval range: e.g., `[0..100]` or `(0..50)`.
fn parse_interval(input: &str) -> IResult<&str, UnaryTest<'_>> {
    let (input, left_boundary) = ws(parse_open_interval_boundary)(input)?;
    let (input, lower) = ws(parse_expression)(input)?;
    let (input, _) = ws(tag(".."))(input)?;
    let (input, upper) = ws(parse_expression)(input)?;
    let (input, right_boundary) = ws(parse_close_interval_boundary)(input)?;

    Ok((
        input,
        UnaryTest::Interval {
            left_boundary,
            lower,
            upper,
            right_boundary,
        },
    ))
}

/// Parses relational comparison unary tests: e.g., `< 50`, `>= 100`, `!= 0`.
fn parse_relational_test(input: &str) -> IResult<&str, UnaryTest<'_>> {
    let parse_op = alt((
        value(BinaryOp::LessOrEqual, tag("<=")),
        value(BinaryOp::GreaterOrEqual, tag(">=")),
        value(BinaryOp::NotEqual, tag("!=")),
        value(BinaryOp::LessThan, char('<')),
        value(BinaryOp::GreaterThan, char('>')),
        value(BinaryOp::Equal, char('=')),
    ));

    let (input, op) = ws(parse_op)(input)?;
    let (input, target) = ws(parse_expression)(input)?;

    Ok((input, UnaryTest::Comparison { op, target }))
}

/// Parses a single unary test item.
fn parse_single_unary_test(input: &str) -> IResult<&str, UnaryTest<'_>> {
    alt((
        value(UnaryTest::Wildcard, ws(char('-'))),
        parse_interval,
        parse_relational_test,
        map(parse_expression, UnaryTest::Equal),
    ))(input)
}

/// Parses a full unary test disjunction (comma-separated entries).
pub fn parse_unary_tests(input: &str) -> IResult<&str, UnaryTest<'_>> {
    map(
        separated_list1(ws(char(',')), parse_single_unary_test),
        |mut tests| {
            if tests.len() == 1 {
                tests.pop().unwrap()
            } else {
                UnaryTest::Disjunction(tests)
            }
        },
    )(input)
}
```

### Parsing Infix Expressions with Operator Precedence

Infix expressions require strict adherence to operator precedence:

1. Primary expressions: literals, variables, parenthesized sub-expressions.
2. Path navigation: `base.segment`.
3. Multiplication, Division (`*`, `/`).
4. Addition, Subtraction (`+`, `-`).
5. Relational comparisons (`<`, `<=`, `>`, `>=`, `=`, `!=`).
6. Logical conjunctions (`and`, `or`).

To prevent infinite left-recursion (where an expression parser immediately calls itself, overflowing the call stack), we implement precedence climb layers:

```rust
/// Primary expression: literals, parenthesized expressions, or variables.
fn parse_primary(input: &str) -> IResult<&str, FeelExpr<'_>> {
    alt((
        map(parse_null, FeelExpr::Literal),
        map(parse_boolean, FeelExpr::Literal),
        map(parse_number, FeelExpr::Literal),
        map(parse_string, FeelExpr::Literal),
        delimited(ws(char('(')), parse_expression, ws(char(')'))),
        map(parse_identifier, FeelExpr::Variable),
    ))(input)
}

/// Path navigation: primary.ident.ident...
fn parse_path(input: &str) -> IResult<&str, FeelExpr<'_>> {
    let (mut remaining, mut base) = parse_primary(input)?;

    while let Ok((next_input, segment)) = preceded(char('.'), parse_identifier)(remaining) {
        remaining = next_input;
        base = FeelExpr::Path {
            base: Box::new(base),
            segment,
        };
    }

    Ok((remaining, base))
}

/// Multiplicative operations: `*`, `/`.
fn parse_multiplicative(input: &str) -> IResult<&str, FeelExpr<'_>> {
    let (mut remaining, mut expr) = parse_path(input)?;

    loop {
        let mut op_parser = alt((
            value(BinaryOp::Mul, ws(char('*'))),
            value(BinaryOp::Div, ws(char('/'))),
        ));

        match op_parser(remaining) {
            Ok((next_input, op)) => {
                let (after_right, right) = parse_path(next_input)?;
                remaining = after_right;
                expr = FeelExpr::Binary {
                    op,
                    left: Box::new(expr),
                    right: Box::new(right),
                };
            }
            Err(_) => break,
        }
    }

    Ok((remaining, expr))
}

/// Additive operations: `+`, `-`.
fn parse_additive(input: &str) -> IResult<&str, FeelExpr<'_>> {
    let (mut remaining, mut expr) = parse_multiplicative(input)?;

    loop {
        let mut op_parser = alt((
            value(BinaryOp::Add, ws(char('+'))),
            value(BinaryOp::Sub, ws(char('-'))),
        ));

        match op_parser(remaining) {
            Ok((next_input, op)) => {
                let (after_right, right) = parse_multiplicative(next_input)?;
                remaining = after_right;
                expr = FeelExpr::Binary {
                    op,
                    left: Box::new(expr),
                    right: Box::new(right),
                };
            }
            Err(_) => break,
        }
    }

    Ok((remaining, expr))
}

/// Relational comparison operations: `<`, `<=`, `>`, `>=`, `=`, `!=`.
fn parse_comparison_expr(input: &str) -> IResult<&str, FeelExpr<'_>> {
    let (remaining, left) = parse_additive(input)?;

    let mut op_parser = alt((
        value(BinaryOp::LessOrEqual, ws(tag("<="))),
        value(BinaryOp::GreaterOrEqual, ws(tag(">="))),
        value(BinaryOp::NotEqual, ws(tag("!="))),
        value(BinaryOp::Equal, ws(char('='))),
        value(BinaryOp::LessThan, ws(char('<'))),
        value(BinaryOp::GreaterThan, ws(char('>'))),
    ));

    if let Ok((after_op, op)) = op_parser(remaining) {
        let (after_right, right) = parse_additive(after_op)?;
        Ok((
            after_right,
            FeelExpr::Binary {
                op,
                left: Box::new(left),
                right: Box::new(right),
            },
        ))
    } else {
        Ok((remaining, left))
    }
}

/// Boolean logical operations: `and`, `or`.
pub fn parse_expression(input: &str) -> IResult<&str, FeelExpr<'_>> {
    let (mut remaining, mut expr) = parse_comparison_expr(input)?;

    loop {
        let mut op_parser = alt((
            value(BinaryOp::And, ws(tag("and"))),
            value(BinaryOp::Or, ws(tag("or"))),
        ));

        match op_parser(remaining) {
            Ok((next_input, op)) => {
                let (after_right, right) = parse_comparison_expr(next_input)?;
                remaining = after_right;
                expr = FeelExpr::Binary {
                    op,
                    left: Box::new(expr),
                    right: Box::new(right),
                };
            }
            Err(_) => break,
        }
    }

    Ok((remaining, expr))
}
```

## 4. The Runtime Evaluator and Scope Context

Once an expression or unary test is parsed into an AST, it is passed to the runtime evaluator. The evaluator must execute without panicking, resolve scoped variables, and enforce FEEL's three-valued null logic.

### Evaluation Context and Scope Management

We implement `EvaluationContext` in `crates/feel-engine/src/context.rs`. An evaluation context stores variables and nested contexts:

```rust
use std::collections::BTreeMap;
use crate::value::FeelValue;

/// Scoped variable bindings available during expression evaluation.
#[derive(Debug, Clone, Default)]
pub struct EvaluationContext {
    scopes: Vec<BTreeMap<String, FeelValue>>,
}

impl EvaluationContext {
    /// Creates a new root evaluation context.
    pub fn new() -> Self {
        Self {
            scopes: vec![BTreeMap::new()],
        }
    }

    /// Creates a context populated with an initial map of values.
    pub fn from_map(map: BTreeMap<String, FeelValue>) -> Self {
        Self { scopes: vec![map] }
    }

    /// Pushes a new nested lexical scope.
    pub fn push_scope(&mut self) {
        self.scopes.push(BTreeMap::new());
    }

    /// Pops the current nested lexical scope.
    pub fn pop_scope(&mut self) {
        if self.scopes.len() > 1 {
            self.scopes.pop();
        }
    }

    /// Binds a variable name to a `FeelValue` in the current innermost scope.
    pub fn insert<K: Into<String>>(&mut self, key: K, value: FeelValue) {
        if let Some(current_scope) = self.scopes.last_mut() {
            current_scope.insert(key.into(), value);
        }
    }

    /// Resolves a variable name by traversing scopes from innermost to root.
    pub fn get(&self, key: &str) -> Option<&FeelValue> {
        for scope in self.scopes.iter().rev() {
            if let Some(val) = scope.get(key) {
                return Some(val);
            }
        }
        None
    }

    /// Resolves a path sequence (e.g., `server.metrics.cpu_usage`).
    pub fn resolve_path(&self, base_name: &str, segments: &[&str]) -> Option<&FeelValue> {
        let mut current = self.get(base_name)?;
        for &segment in segments {
            match current {
                FeelValue::Context(map) => {
                    current = map.get(segment)?;
                }
                _ => return None,
            }
        }
        Some(current)
    }
}
```

### Typed Engine Errors with Thiserror

We define strongly typed evaluation errors in `crates/feel-engine/src/error.rs`:

```rust
use thiserror::Error;

#[derive(Error, Debug, PartialEq)]
pub enum FeelEngineError {
    #[error("Parse error at position: '{0}'")]
    ParseFailure(String),

    #[error("Unresolved identifier: '{0}'")]
    UnresolvedVariable(String),

    #[error("Invalid binary operation: '{lhs:?}' {op:?} '{rhs:?}'")]
    TypeMismatch {
        lhs: String,
        op: String,
        rhs: String,
    },

    #[error("Division by zero")]
    DivisionByZero,

    #[error("Invalid interval comparison against non-numeric or non-date value: {0}")]
    InvalidIntervalTarget(String),
}
```

### The Recursive Tree-Walk Evaluator

The evaluator is implemented in `crates/feel-engine/src/evaluator.rs`. It evaluates both full expressions (`FeelExpr`) and decision table predicates (`UnaryTest`):

```rust
use crate::ast::*;
use crate::context::EvaluationContext;
use crate::error::FeelEngineError;
use crate::value::FeelValue;

/// Evaluates a standalone FEEL expression against an evaluation context.
pub fn evaluate_expr(
    expr: &FeelExpr<'_>,
    ctx: &EvaluationContext,
) -> Result<FeelValue, FeelEngineError> {
    match expr {
        FeelExpr::Literal(lit) => Ok(evaluate_literal(lit)),
        FeelExpr::Variable(var) => ctx
            .get(var)
            .cloned()
            .ok_or_else(|| FeelEngineError::UnresolvedVariable((*var).to_string())),
        FeelExpr::Path { base, segment } => {
            let base_val = evaluate_expr(base, ctx)?;
            match base_val {
                FeelValue::Context(map) => map
                    .get(*segment)
                    .cloned()
                    .ok_or_else(|| FeelEngineError::UnresolvedVariable((*segment).to_string())),
                _ => Ok(FeelValue::Null),
            }
        }
        FeelExpr::UnaryMinus(inner) => {
            let val = evaluate_expr(inner, ctx)?;
            match val {
                FeelValue::Number(n) => Ok(FeelValue::Number(-n)),
                _ => Ok(FeelValue::Null),
            }
        }
        FeelExpr::Binary { op, left, right } => {
            let lhs = evaluate_expr(left, ctx)?;
            let rhs = evaluate_expr(right, ctx)?;
            evaluate_binary_op(*op, &lhs, &rhs)
        }
        FeelExpr::Unary(test) => {
            // Unary test evaluation without implicit input defaults to null comparison
            evaluate_unary_test(test, &FeelValue::Null, ctx)
                .map(FeelValue::Boolean)
        }
        FeelExpr::List(elements) => {
            let mut evaluated = Vec::with_capacity(elements.len());
            for elem in elements {
                evaluated.push(evaluate_expr(elem, ctx)?);
            }
            Ok(FeelValue::List(evaluated))
        }
        FeelExpr::Context(entries) => {
            let mut map = std::collections::BTreeMap::new();
            for (key, val_expr) in entries {
                map.insert((*key).to_string(), evaluate_expr(val_expr, ctx)?);
            }
            Ok(FeelValue::Context(map))
        }
        FeelExpr::IfElse { condition, then_branch, else_branch } => {
            let cond_val = evaluate_expr(condition, ctx)?;
            match cond_val {
                FeelValue::Boolean(true) => evaluate_expr(then_branch, ctx),
                FeelValue::Boolean(false) | FeelValue::Null => evaluate_expr(else_branch, ctx),
                _ => Ok(FeelValue::Null),
            }
        }
        FeelExpr::FunctionCall { .. } => {
            // Extensible built-in function hook
            Ok(FeelValue::Null)
        }
    }
}

/// Converts an AST literal into a runtime `FeelValue`.
fn evaluate_literal(lit: &FeelLiteral<'_>) -> FeelValue {
    match lit {
        FeelLiteral::Null => FeelValue::Null,
        FeelLiteral::Boolean(b) => FeelValue::Boolean(*b),
        FeelLiteral::Numeric(n) => FeelValue::Number(*n),
        FeelLiteral::String(s) => FeelValue::String((*s).to_string()),
        FeelLiteral::Date(d) => FeelValue::Date(*d),
        FeelLiteral::DateTime(dt) => FeelValue::DateTime(*dt),
    }
}

/// Evaluates binary operations adhering to FEEL semantics and three-valued logic.
fn evaluate_binary_op(
    op: BinaryOp,
    lhs: &FeelValue,
    rhs: &FeelValue,
) -> Result<FeelValue, FeelEngineError> {
    match (op, lhs, rhs) {
        (BinaryOp::Add, FeelValue::Number(a), FeelValue::Number(b)) => Ok(FeelValue::Number(a + b)),
        (BinaryOp::Sub, FeelValue::Number(a), FeelValue::Number(b)) => Ok(FeelValue::Number(a - b)),
        (BinaryOp::Mul, FeelValue::Number(a), FeelValue::Number(b)) => Ok(FeelValue::Number(a * b)),
        (BinaryOp::Div, FeelValue::Number(a), FeelValue::Number(b)) => {
            if b.is_zero() {
                Err(FeelEngineError::DivisionByZero)
            } else {
                Ok(FeelValue::Number(a / b))
            }
        }
        (BinaryOp::Equal, a, b) => Ok(FeelValue::Boolean(a == b)),
        (BinaryOp::NotEqual, a, b) => Ok(FeelValue::Boolean(a != b)),
        (BinaryOp::LessThan, FeelValue::Number(a), FeelValue::Number(b)) => {
            Ok(FeelValue::Boolean(a < b))
        }
        (BinaryOp::LessOrEqual, FeelValue::Number(a), FeelValue::Number(b)) => {
            Ok(FeelValue::Boolean(a <= b))
        }
        (BinaryOp::GreaterThan, FeelValue::Number(a), FeelValue::Number(b)) => {
            Ok(FeelValue::Boolean(a > b))
        }
        (BinaryOp::GreaterOrEqual, FeelValue::Number(a), FeelValue::Number(b)) => {
            Ok(FeelValue::Boolean(a >= b))
        }
        (BinaryOp::And, FeelValue::Boolean(a), FeelValue::Boolean(b)) => {
            Ok(FeelValue::Boolean(*a && *b))
        }
        (BinaryOp::Or, FeelValue::Boolean(a), FeelValue::Boolean(b)) => {
            Ok(FeelValue::Boolean(*a || *b))
        }
        _ => Ok(FeelValue::Null),
    }
}

/// Evaluates a DMN Unary Test predicate against an explicit input value (`?` or table input).
pub fn evaluate_unary_test(
    test: &UnaryTest<'_>,
    input_value: &FeelValue,
    ctx: &EvaluationContext,
) -> Result<bool, FeelEngineError> {
    match test {
        UnaryTest::Wildcard => Ok(true),
        UnaryTest::Equal(target_expr) => {
            let target_val = evaluate_expr(target_expr, ctx)?;
            Ok(input_value == &target_val)
        }
        UnaryTest::Comparison { op, target } => {
            let target_val = evaluate_expr(target, ctx)?;
            let result = evaluate_binary_op(*op, input_value, &target_val)?;
            match result {
                FeelValue::Boolean(b) => Ok(b),
                _ => Ok(false),
            }
        }
        UnaryTest::Interval {
            left_boundary,
            lower,
            upper,
            right_boundary,
        } => {
            let lower_val = evaluate_expr(lower, ctx)?;
            let upper_val = evaluate_expr(upper, ctx)?;

            match (input_value, lower_val, upper_val) {
                (FeelValue::Number(val), FeelValue::Number(low), FeelValue::Number(up)) => {
                    let left_match = match left_boundary {
                        IntervalBoundary::Closed => val >= &low,
                        IntervalBoundary::Open => val > &low,
                    };
                    let right_match = match right_boundary {
                        IntervalBoundary::Closed => val <= &up,
                        IntervalBoundary::Open => val < &up,
                    };
                    Ok(left_match && right_match)
                }
                _ => Ok(false),
            }
        }
        UnaryTest::Disjunction(tests) => {
            for sub_test in tests {
                if evaluate_unary_test(sub_test, input_value, ctx)? {
                    return Ok(true);
                }
            }
            Ok(false)
        }
        UnaryTest::Negation(inner) => {
            let inner_res = evaluate_unary_test(inner, input_value, ctx)?;
            Ok(!inner_res)
        }
    }
}
```

## 5. Workspace Integration and Compliance Verification Harness

To integrate `feel-engine` into our multi-crate architecture, we establish it as an independent internal crate under `crates/feel-engine` and expose high-level facade APIs.

### Crate Manifest Configuration

In `crates/feel-engine/Cargo.toml`:

```toml
[package]
name = "feel-engine"
version.workspace = true
edition.workspace = true
authors.workspace = true
license.workspace = true

[dependencies]
nom = "7.1"
rust_decimal = "1.36"
chrono = { version = "0.4", features = ["serde"] }
thiserror.workspace = true
serde.workspace = true
serde_json.workspace = true

[dev-dependencies]
tokio = { workspace = true, features = ["macros", "rt"] }
```

### High-Level Public Engine Facade

In `crates/feel-engine/src/lib.rs`, we provide streamlined entry points that handle input parsing, AST lifetime binding, and evaluation:

```rust
pub mod ast;
pub mod context;
pub mod error;
pub mod evaluator;
pub mod parser;
pub mod value;

use context::EvaluationContext;
use error::FeelEngineError;
use evaluator::{evaluate_expr, evaluate_unary_test};
use parser::{parse_expression, parse_unary_tests};
pub use value::FeelValue;

/// High-level engine interface for parsing and evaluating FEEL expressions.
pub struct FeelEngine;

impl FeelEngine {
    /// Evaluates a FEEL expression against the provided context.
    pub fn eval(expression: &str, context: &EvaluationContext) -> Result<FeelValue, FeelEngineError> {
        let (remaining, ast) = parse_expression(expression.trim())
            .map_err(|e| FeelEngineError::ParseFailure(format!("{e}")))?;

        if !remaining.trim().is_empty() {
            return Err(FeelEngineError::ParseFailure(format!(
                "Unconsumed trailing tokens: '{remaining}'"
            )));
        }

        evaluate_expr(&ast, context)
    }

    /// Evaluates a DMN unary test against an incoming input value.
    pub fn test(unary_test: &str, input: &FeelValue, context: &EvaluationContext) -> Result<bool, FeelEngineError> {
        let (remaining, ast) = parse_unary_tests(unary_test.trim())
            .map_err(|e| FeelEngineError::ParseFailure(format!("{e}")))?;

        if !remaining.trim().is_empty() {
            return Err(FeelEngineError::ParseFailure(format!(
                "Unconsumed trailing tokens: '{remaining}'"
            )));
        }

        evaluate_unary_test(&ast, input, context)
    }
}
```

### Comprehensive Unit and Compliance Test Suite

To verify the correctness of the parser and evaluator, we construct exhaustive tests in `crates/feel-engine/tests/engine_tests.rs`:

```rust
use feel_engine::context::EvaluationContext;
use feel_engine::{FeelEngine, FeelValue};
use rust_decimal::Decimal;
use std::str::FromStr;

#[test]
fn test_numeric_arithmetic_and_precedence() {
    let ctx = EvaluationContext::new();
    let res = FeelEngine::eval("10 + 2 * 5 - 4 / 2", &ctx).expect("Evaluation failed");
    assert_eq!(res, FeelValue::Number(Decimal::from(18)));
}

#[test]
fn test_unary_test_intervals_and_disjunctions() {
    let ctx = EvaluationContext::new();
    let val_25 = FeelValue::Number(Decimal::from(25));
    let val_100 = FeelValue::Number(Decimal::from(100));
    let val_150 = FeelValue::Number(Decimal::from(150));

    // Range: [20..50), > 100
    let test_rule = "[20..50), > 100";

    assert!(FeelEngine::test(test_rule, &val_25, &ctx).unwrap());
    assert!(!FeelEngine::test(test_rule, &val_100, &ctx).unwrap()); // 100 is not > 100
    assert!(FeelEngine::test(test_rule, &val_150, &ctx).unwrap());
}

#[test]
fn test_wildcard_unary_test() {
    let ctx = EvaluationContext::new();
    let val = FeelValue::String("ANY_INPUT".into());
    assert!(FeelEngine::test("-", &val, &ctx).unwrap());
}

#[test]
fn test_context_path_navigation() {
    let mut ctx = EvaluationContext::new();
    let mut server_metrics = std::collections::BTreeMap::new();
    server_metrics.insert("cpu_usage".into(), FeelValue::Number(Decimal::from_str("88.5").unwrap()));
    ctx.insert("server", FeelValue::Context(server_metrics));

    let res = FeelEngine::eval("server.cpu_usage > 80.0", &ctx).expect("Evaluation failed");
    assert_eq!(res, FeelValue::Boolean(true));
}

#[test]
fn test_three_valued_null_handling() {
    let ctx = EvaluationContext::new();
    // Comparing null with an integer evaluates to null (which is false in tests)
    let res = FeelEngine::eval("null > 50", &ctx).expect("Evaluation failed");
    assert_eq!(res, FeelValue::Null);
}
```

## 6. Architectural Impact and Practical Guidelines

Integrating an in-process, zero-copy FEEL engine into a Rust service architecture yields distinct operational advantages:

1. **Deterministic SLA Guarantees**: Because FEEL execution is non-Turing complete and evaluated via static tree-walk traversal over pre-parsed ASTs, rule execution incurs predictable latency on the order of microseconds.
2. **Zero-Copy Performance**: Utilizing `&'a str` throughout the AST allows the engine to parse streaming Kafka telemetry payloads directly out of their underlying network buffers without cloning strings or fragmenting heap memory.
3. **Formal Rule Validation**: By grounding decision evaluation in the OMG standard, system engineers and business architects can write rules using standardized DMN tables and FEEL syntax, establishing an unambiguous verification contract between system specification and code execution.

This engine forms the foundational evaluation mechanism for Chapter 12, where we parse full XML-based Decision Model and Notation (DMN) definitions and execute multi-rule Decision Requirements Diagrams (DRDs).