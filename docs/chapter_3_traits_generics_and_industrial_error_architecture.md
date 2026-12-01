---
title: "Chapter 3: Traits, Generics, and Industrial Error Architecture"
subtitle: "Building Composable Infrastructure"
aliases:
  - "Chapter 3"
description: "Replaces class hierarchies with traits and generics, compares static and dynamic dispatch, and builds a two-tier error architecture with thiserror and anyhow, producing a decoupled, trait-driven log pipeline with serde serialization."
type: "chapter"
chapter: 3
part: 1
part_title: "Core Language & Systems Memory Architecture"
primary_domain: "Traits & Errors"
reading_order: 5
previous: "[[chapter_2_demystifying_the_borrow_checker|Chapter 2]]"
next: "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
prerequisites:
  - "[[chapter_1_getting_started_with_rust_development|Chapter 1]]"
  - "[[chapter_2_demystifying_the_borrow_checker|Chapter 2]]"
recommended_prerequisites: []
assumed_knowledge:
  - "Familiarity with interfaces or polymorphism in another language"
learning_objectives:
  - "Define traits and generic bounds with impl Trait and where clauses"
  - "Choose between monomorphization (static dispatch) and dyn Trait (dynamic dispatch, fat pointers)"
  - "Implement standard library traits such as Display, TryFrom and Iterator"
  - "Model domain errors with thiserror and add application context with anyhow"
  - "Serialize structured data with serde"
key_concepts:
  - "[[anyhow]]"
  - "[[Associated Types]]"
  - "[[Clone Trait]]"
  - "[[Context Enrichment]]"
  - "[[Dynamically Sized Types and Fat Pointers]]"
  - "[[Lifetime Elision]]"
  - "[[Monomorphization]]"
  - "[[Option and Result]]"
  - "[[Orphan Rule]]"
  - "[[Pattern Matching]]"
  - "[[Question Mark Operator]]"
  - "[[thiserror]]"
  - "[[Trait Bounds]]"
  - "[[Trait Objects]]"
  - "[[Traits]]"
technologies:
  - "serde"
  - "serde_json"
  - "thiserror"
  - "anyhow"
deliverable: "A decoupled, trait-driven log processing pipeline with pluggable sources, custom iterator streaming and structured JSON serialization."
artifacts:
  - "log-inspector"
milestone_gate: "Gate 1: Foundations Mastery (after Chapter 3)"
learning_tracks:
  - "Track A: Full Systems Architecture"
  - "Track B: Backend Infrastructure & Data Engineering"
  - "Track C: Formal Verification & Enterprise Governance"
external_resources:
  - "The Rust Programming Language (\"The Book\")"
  - "Rustlings & 100 Exercises to Learn Rust"
  - "Effective Rust (David Drysdale)"
tags:
  - "chapter"
  - "part-1"
---

# Chapter 3: Traits, Generics, and Industrial Error Architecture — Building Composable Infrastructure

In Chapter 1, we introduced the fundamental syntax, data structures, and basic error-handling primitives of Rust through our command-line telemetry tool, `log-inspector`. In Chapter 2, we dissected Rust's memory model, demonstrating how ownership, affine move semantics, shared versus exclusive borrowing, and lifetime parameters (`'a`) enable zero-copy log slice inspection without a runtime garbage collector.

However, our `log-inspector` codebase remains fundamentally rigid. It operates exclusively on hard-coded in-memory byte buffers or raw file descriptors. In dynamic object-oriented languages like Python or Ruby, extending software to ingest from diverse sources (such as standard input, compressed archives, local files, or TCP sockets) is accomplished through class inheritance, method overriding, and runtime duck typing (`hasattr`). In Perl, polymorphism relies on package symbol tables and dynamic method resolution.

Rust rejects classical inheritance hierarchies entirely. It does not have classes, virtual base methods, or subtype inheritance. Instead, Rust achieves polymorphism and code composition through **traits** and **generics**. Traits define decoupled behavioral contracts that can be resolved at compile time with zero runtime overhead through **monomorphization (static dispatch)**, or at runtime through **trait objects (dynamic dispatch)**. Furthermore, moving from a prototype to an industrial systems service demands an institutionalized error-handling strategy that cleanly separates strongly typed library domain errors from contextual application-level diagnostics.

This chapter rebuilds `log-inspector` into an extensible, streaming telemetry engine, mastering trait design, generic bounds, vtable mechanics, standard library integration, and production-grade error management with `thiserror` and `anyhow`.

## 1. The Demise of Class Hierarchies: Traits as Behavioral Contracts

Scripting engineers entering systems programming often attempt to map classical object-oriented patterns onto Rust structs. In languages like Python, an engineer creates an abstract base class `BaseLogSource` with empty methods, and subclasses `FileLogSource` and `TcpLogSource` inherit state and behavior.

This approach has well-documented architectural flaws in high-performance computing:

1. **Fragile Base Class Problem**: Changes to the base class invisibly corrupt subclass invariants.
2. **Coupled Memory Layouts**: Subclasses inherit internal fields, preventing data-oriented, cache-friendly memory arrangements.
3. **Pervasive Indirection**: Object-oriented runtimes resolve methods by traversing pointer-chasing method resolution orders (MRO) or prototype chains, defeating hardware instruction cache prefetching and preventing compiler inlining.

Rust separates data representation (defined strictly in `struct` and `enum` declarations) from behavior (defined in `trait` declarations and implemented across `impl` blocks). A trait establishes an interface contract: any type that implements the trait promises to provide concrete implementations for the specified method signatures.

```rust
use std::io::{self, Read};

/// Core telemetry entry containing a timestamp and message payload.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct TelemetryRecord {
    pub timestamp_epoch_ms: u64,
    pub raw_payload: String,
}

/// Abstract contract for reading raw telemetry streams.
pub trait LogSource {
    /// Associated error type specific to the underlying ingestion mechanism.
    type Error: std::error::Error + Send + Sync + 'static;

    /// Attempts to read the next telemetry record from the source.
    /// Returns Ok(None) when the stream reaches EOF.
    fn next_record(&mut self) -> Result<Option<TelemetryRecord>, Self::Error>;

    /// Optional default implementation: skips records until a predicate evaluates to true.
    fn skip_until<F>(&mut self, mut predicate: F) -> Result<Option<TelemetryRecord>, Self::Error>
    where
        F: FnMut(&TelemetryRecord) -> bool,
    {
        while let Some(record) = self.next_record()? {
            if predicate(&record) {
                return Ok(Some(record));
            }
        }
        Ok(None)
    }
}
```

### Associated Types vs. Generic Parameters

Notice the declaration `type Error: std::error::Error + ...;` within the `LogSource` trait. This is an **associated type**, not a generic type parameter (`LogSource<E>`).

The distinction between associated types and generic parameters is a critical design decision in Rust:

- **Generic Parameters (**`**Trait<T>**`**)**: Allow a single concrete type to implement the same trait multiple times for different input types. For example, `From<u32>` and `From<u16>` can both be implemented for `u64`.
- **Associated Types (**`**trait Trait { type Output; }**`**)**: Enforce that for any concrete type implementing the trait, there is exactly **one** canonical output type. A `FileSource` has one specific error type; allowing `FileSource` to implement `LogSource<IoError>` and simultaneously `LogSource<NetworkError>` would introduce ambiguity that forces callers to provide turbofish annotations (`source.next_record::<IoError>()`) at every call site.

## 2. Static Monomorphization vs. Dynamic Trait Objects (`dyn`)

When writing functions that consume trait-implementing types, Rust gives the systems architect two execution models: **Static Dispatch** and **Dynamic Dispatch**. Understanding the mechanical divergence between these two approaches is paramount for building high-throughput systems.

### Static Dispatch via Monomorphization

Static dispatch is the default in Rust. It is expressed using trait bounds on generic parameters (`fn ingest<S: LogSource>(source: &mut S)`) or the syntactic sugar `impl Trait` (`fn ingest(source: &mut impl LogSource)`).

When the Rust compiler (`rustc`) encounters a generic function, it performs **monomorphization**. It analyzes every call site across the entire crate graph, determines the concrete types passed to the function, and generates a dedicated, specialized copy of the compiled machine code for each unique type.

```rust
// Generic function with static dispatch
pub fn drain_source<S: LogSource>(source: &mut S, limit: usize) -> Result<Vec<TelemetryRecord>, S::Error> {
    let mut records = Vec::with_capacity(limit);
    while records.len() < limit {
        match source.next_record()? {
            Some(record) => records.push(record),
            None => break,
        }
    }
    Ok(records)
}
```

#### Architectural Implications of Static Dispatch:

1. **Zero Runtime Overhead**: Function calls are direct relative jumps (`CALL <symbol>`) rather than indirect pointer dereferences.
2. **Aggressive Inlining**: Because the compiler knows the exact callee at compile time, the LLVM optimization pipeline can inline the method body directly into the caller, eliminating function call prologue/epilogue overhead and vectorizing internal loops.
3. **Binary Footprint Expansion ("Code Bloat")**: Compiling `drain_source` for ten different sources generates ten distinct binary functions in the executable `.text` segment. For massive systems, this can impact CPU instruction cache (I-cache) line locality.

### Dynamic Dispatch via Trait Objects (`dyn Trait`)

Static dispatch requires the compiler to know every concrete type at compile time. However, real-world systems frequently encounter scenarios requiring **heterogeneous collections**—for instance, an array containing three file sources, two socket sources, and one standard input reader.

Because each concrete struct has a different size in memory, a standard `Vec<T>` cannot store them directly. Rust resolves this using **Trait Objects**, denoted as `dyn Trait`. Because the size of a trait object cannot be known at compile time, it must always appear behind a pointer: `&dyn LogSource`, `&mut dyn LogSource`, or `Box<dyn LogSource>`.

```rust
use std::error::Error;

/// Dynamic dispatcher managing an arbitrary collection of disparate sources.
pub struct TelemetryMultiplexer {
    // Stores boxed trait objects with type-erased errors
    sources: Vec<Box<dyn LogSource<Error = Box<dyn Error + Send + Sync>>>>,
}

impl TelemetryMultiplexer {
    pub fn new() -> Self {
        Self { sources: Vec::new() }
    }

    pub fn register(&mut self, source: Box<dyn LogSource<Error = Box<dyn Error + Send + Sync>>>) {
        self.sources.push(source);
    }
}
```

#### The Fat Pointer and Vtable Memory Layout

A pointer to a concrete type in Rust (e.g., `&FileSource`) is a thin pointer: an 8-byte scalar containing a single 64-bit virtual memory address.

A trait object pointer (e.g., `&dyn LogSource` or `Box<dyn LogSource>`) is a **Fat Pointer** composed of exactly two 64-bit words (16 bytes total):

|   |   |   |
|---|---|---|
|Word Offset|Component|Description & Target|
|`Word 0 (0..8 bytes)`|**Data Pointer (**`***mut ()**`**)**|Points directly to the concrete instance located on the heap or stack.|
|`Word 1 (8..16 bytes)`|**Vtable Pointer (**`***const ()**`**)**|Points to the static Virtual Method Table (vtable) generated by the compiler.|

The vtable itself resides in the read-only data section (`.rodata`) of the compiled binary and contains four standard descriptors:

1. **Instance Size**: Size of the underlying concrete type in bytes, required for deallocation.
2. **Instance Alignment**: Alignment constraint of the type in bytes.
3. **Destructor (**`**drop_in_place**`**)**: Function pointer to release resources when the trait object drops.
4. **Method Function Pointers**: Pointers to the concrete implementations (`next_record`, `skip_until`).

When calling `source.next_record()` on a trait object, the CPU executes two sequential dereferences:

1. Dereference the vtable pointer to locate the function pointer for `next_record`.
2. Call the function pointer, passing the data pointer as the hidden `self` argument.

This indirect branch incurs a CPU pipeline stall if branch predictors miss, and entirely prevents compiler inlining across the boundary.

### Architectural Decision Framework: Static vs. Dynamic Dispatch

|   |   |   |
|---|---|---|
|Dimension|Static Dispatch (`impl Trait`, `<T: Trait>`)|Dynamic Dispatch (`Box<dyn Trait>`, `&dyn Trait`)|
|**Execution Cost**|Zero overhead; directly inlined machine instructions.|Indirect function pointer dereference; prevents inlining.|
|**Memory Representation**|Thin pointer (8 bytes) or inline stack struct.|Fat pointer (16 bytes: data pointer + vtable pointer).|
|**Heterogeneous Collections**|Impossible; every element in a `Vec<T>` must have identical type.|Supported; `Vec<Box<dyn Trait>>` stores disparate types.|
|**Binary Size**|Expands proportionally to the number of instantiated types.|Minimal; exactly one function implementation compiled.|
|**Object Safety**|No restrictions.|Trait must satisfy object safety rules (e.g., no `Self: Sized`).|

### Object Safety Rules (`E0038`)

Not all traits can be turned into trait objects. The compiler enforces **Object Safety**. If a trait violates any of the following invariants, attempting to declare `dyn Trait` causes compiler failure `error[E0038]`:

1. **The trait must not require** `**Self: Sized**`: The trait object itself is dynamically sized (`?Sized`).
2. **Methods must not return** `**Self**`: The caller cannot know the size of `Self` when invoking through a vtable.
3. **Methods must not have generic type parameters**: A vtable cannot hold an infinite number of monomorphized function pointers.
4. **All associated functions must take an explicit** `**self**` **receiver**: Static helper methods (like `fn new() -> Self`) cannot be called via a dynamic instance reference.

## 3. Implementing the Standard Library Trait Fabric

Idiomatic Rust systems feel coherent because all crates converge on standard library traits. By implementing these core contracts, our domain types automatically integrate with language syntax, formatters, and iterator pipelines.

### Debug and Display: Developer Tracing vs. User Presentation

Rust deliberately bifurcates string formatting into two traits:

- `std::fmt::Debug` (`{:?}`): Intended for developers, logging infrastructure, and test diagnostics. Almost always derived automatically via `#[derive(Debug)]`.
- `std::fmt::Display` (`{}`): Intended for user-facing terminal outputs and client rendering. Must be implemented manually, defining explicit formatting policies.

```rust
use std::fmt;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TelemetryLevel {
    Trace,
    Debug,
    Info,
    Warn,
    Error,
    Fatal,
}

impl fmt::Display for TelemetryLevel {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let label = match self {
            Self::Trace => "TRACE",
            Self::Debug => "DEBUG",
            Self::Info  => "INFO ",
            Self::Warn  => "WARN ",
            Self::Error => "ERROR",
            Self::Fatal => "FATAL",
        };
        write!(f, "[{label}]")
    }
}
```

### Infallible vs. Fallible Conversions: `From`, `Into`, and `TryFrom`

In Python, type conversion is implicit or performed via ad-hoc constructors (`dict(items)`). In Rust, conversions follow strict mathematical properties:

- `From<T>`: Infallible conversion. If `T` implements `From<U>`, then `U` automatically implements `Into<T>` via a blanket implementation in `core`. Never implement `Into` directly; always implement `From`.
- `TryFrom<T>`: Fallible conversion returning `Result<Self, Self::Error>`. Used when converting raw primitive representations (such as parsing integer status codes) into domain enums.

```rust
use std::convert::TryFrom;
use std::fmt;

#[derive(Debug, PartialEq, Eq)]
pub struct InvalidLevelError(pub String);

impl fmt::Display for InvalidLevelError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "Invalid telemetry severity identifier: '{}'", self.0)
    }
}

impl std::error::Error for InvalidLevelError {}

impl TryFrom<&str> for TelemetryLevel {
    type Error = InvalidLevelError;

    // `Self::Error` would be ambiguous here, because TelemetryLevel has a variant named `Error`.
    fn try_from(value: &str) -> Result<Self, InvalidLevelError> {
        match value.trim().to_uppercase().as_str() {
            "TRACE" => Ok(Self::Trace),
            "DEBUG" => Ok(Self::Debug),
            "INFO"  => Ok(Self::Info),
            "WARN"  => Ok(Self::Warn),
            "ERROR" => Ok(Self::Error),
            "FATAL" => Ok(Self::Fatal),
            other   => Err(InvalidLevelError(other.to_string())),
        }
    }
}
```

### The Engine Room: Implementing `Iterator` for Streaming Processing

In Chapter 1, our log parsing loaded lines eagerly into an allocated `Vec`. In Chapter 2, we introduced zero-copy string slices. Now, we elevate `log-inspector` to a high-throughput streaming engine by implementing `std::iter::Iterator`.

The `Iterator` trait requires only a single method: `fn next(&mut self) -> Option<Self::Item>`. Once implemented, our parser gains access to over seventy built-in combinators (`filter`, `map`, `fold`, `take_while`, `enumerate`) that compile down to vectorized assembly loops without intermediate heap allocations.

```rust
/// A streaming log parser holding a borrowed cursor over newline-delimited bytes.
pub struct StreamingLogParser<'a> {
    remainder: &'a str,
    line_number: usize,
}

impl<'a> StreamingLogParser<'a> {
    pub fn new(input: &'a str) -> Self {
        Self {
            remainder: input,
            line_number: 0,
        }
    }
}

#[derive(Debug, PartialEq, Eq)]
pub struct ParsedRecord<'a> {
    pub line: usize,
    pub level: TelemetryLevel,
    pub payload: &'a str,
}

impl<'a> Iterator for StreamingLogParser<'a> {
    type Item = Result<ParsedRecord<'a>, String>;

    fn next(&mut self) -> Option<Self::Item> {
        if self.remainder.is_empty() {
            return None;
        }

        // Find next newline delimiter without allocating
        let (raw_line, next_remainder) = match self.remainder.split_once('\n') {
            Some((line, rest)) => (line, rest),
            None => (self.remainder, ""),
        };

        self.remainder = next_remainder;
        self.line_number += 1;

        let trimmed = raw_line.trim();
        if trimmed.is_empty() {
            // Recurse to skip empty lines
            return self.next();
        }

        // Parse format: LEVEL: message
        let result = match trimmed.split_once(':') {
            Some((lvl_str, msg)) => match TelemetryLevel::try_from(lvl_str) {
                Ok(level) => Ok(ParsedRecord {
                    line: self.line_number,
                    level,
                    payload: msg.trim(),
                }),
                Err(e) => Err(format!("Line {}: {}", self.line_number, e)),
            },
            None => Err(format!("Line {}: Malformed record missing ':' separator", self.line_number)),
        };

        Some(result)
    }
}
```

## 4. Production Error Architecture: The `thiserror` and `anyhow` Dichotomy

In interpreted scripting languages, error handling relies heavily on runtime exception unwinding (`raise RuntimeError(...)` / `try...except`). A common failure in production Python systems is the unhandled exception that bubbles up three levels and crashes a worker process.

In Rust, all recoverable errors are values typed as `Result<T, E>`. However, naive Rust code quickly suffers from two antipatterns:

1. **Stringly-Typed Errors**: Returning `Result<T, String>` or calling `.unwrap()`/`.expect()` everywhere, discarding structured machine-readable error contexts.
2. **Monolithic Error Enums**: Creating a single 500-line `AppError` enum containing every possible error across database, network, file system, and serialization domains, tightly coupling unrelated subsystems.

Modern production Rust employs an architectural bifurcation separating the application orchestration boundary from internal domain crates:

|   |   |   |   |
|---|---|---|---|
|Layer|Primary Crate|Responsibility|Key Characteristics|
|**Application Layer** (`main.rs`, CLI, HTTP Handlers)|`anyhow`|Contextual diagnostic reporting and user error display.|Dynamic error trapping (`anyhow::Error`), `.context()` enrichment, backtrace capture.|
|**Domain / Library Layer** (Core crates, internal libraries)|`thiserror`|Strongly typed programmatic error modeling.|Static enum variants, auto-generated `Display` and `From` implementations, zero runtime overhead.|

### Domain Errors with `thiserror`

Libraries and internal domain modules must provide strongly typed error enums so callers can programmatically react to distinct failure modes (e.g., retrying on connection timeout, but failing fast on authentication rejection).

The `thiserror` crate provides procedural macros that implement `std::error::Error`, `std::fmt::Display`, and `From` conversions at compile time with zero runtime cost.

```rust
use std::io;
use thiserror::Error;

/// Structured domain errors for the log ingestion pipeline.
#[derive(Error, Debug)]
pub enum IngestionError {
    #[error("I/O error reading telemetry stream: {0}")]
    Io(#[from] io::Error),

    #[error("Corruption at line {line}: {reason}")]
    CorruptRecord {
        line: usize,
        reason: String,
    },

    #[error("Unsupported log format version: expected <= {expected}, found {found}")]
    VersionMismatch {
        expected: u32,
        found: u32,
    },

    #[error("Authentication rejected for client: {client_id}")]
    Unauthorized {
        client_id: String,
    },
}
```

When an `io::Error` occurs in a function returning `Result<T, IngestionError>`, applying the `?` operator automatically invokes the generated `From<io::Error>` implementation, converting the standard error into `IngestionError::Io` without manual wrapping.

### Application Context with `anyhow`

At the application boundary (`main.rs` or high-level orchestration controllers), the caller rarely needs to inspect every specific enum variant. Instead, the application needs to:

1. Capture any error that implements `std::error::Error`.
2. Attach operational context explaining _what_ the application was doing when the failure occurred.
3. Print a clean, formatted diagnostic cause chain if the application terminates.

The `anyhow` crate provides `anyhow::Result<T>` and the `Context` extension trait:

```rust
use anyhow::{Context, Result};
use std::fs::File;
use std::io::Read;

/// High-level ingestion driver orchestrating domain components.
pub fn run_telemetry_pipeline(config_path: &str) -> Result<()> {
    let mut file = File::open(config_path)
        .with_context(|| format!("Failed to access configuration file at '{}'", config_path))?;

    let mut buffer = String::new();
    file.read_to_string(&mut buffer)
        .with_context(|| format!("Failed to read content from '{}'", config_path))?;

    // Domain processing logic here...

    Ok(())
}
```

If `config_path` does not exist, `anyhow` prints a structured causal traceback:

```text
Error: Failed to access configuration file at '/etc/telemetry/daemon.conf'

Caused by:
    No such file or directory (os error 2)
```

## 5. Compile-Time Structured Serialization with Serde

Modern telemetry infrastructure relies on structured data interchange (JSON, CBOR, Protocol Buffers). In Python, converting an object to JSON relies on dynamic runtime reflection (`json.dumps(obj.__dict__)`), which inspects object symbol tables at runtime.

Rust achieves serialization and deserialization with zero runtime reflection through **Serde (Serialize / Deserialize)**. Serde uses Rust's procedural macro system to generate an efficient Visitor-pattern state machine at compile time.

```rust
use serde::{Deserialize, Serialize};

#[derive(Serialize, Deserialize, Debug, PartialEq)]
#[serde(rename_all = "snake_case")]
pub struct StructuredLogEvent {
    pub timestamp: u64,
    pub service_name: String,
    pub level: String,
    pub message: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub trace_id: Option<String>,
}
```

### Zero-Copy Deserialization with Borrowed Lifetimes

Serde can deserialize strings without allocating new heap memory by deserializing into borrowed string slices (`&'a str`) that point directly into the input buffer:

```rust
use serde::Deserialize;

#[derive(Deserialize, Debug)]
pub struct BorrowedLogEvent<'a> {
    pub timestamp: u64,
    pub service_name: &'a str,
    pub message: &'a str,
}
```

When deserializing a 100 megabyte JSON file into a `Vec<BorrowedLogEvent<'a>>`, Serde does not allocate millions of individual `String` objects on the heap. It validates the UTF-8 boundaries and stores pointers back into the original memory buffer, reducing memory consumption and CPU cache invalidations by orders of magnitude.

## 6. Complete Implementation: The Composable Telemetry Engine

To synthesize trait contracts, dynamic trait objects, standard library traits, `thiserror`, `anyhow`, and `serde`, we now construct the full, production-ready `log-inspector` engine.

### Project Manifest (`Cargo.toml`)

```toml
[package]
name = "log-inspector"
version = "0.3.0"
edition = "2021"

[dependencies]
thiserror = "1.0"
anyhow = "1.0"
serde = { version = "1.0", features = ["derive"] }
serde_json = "1.0"
```

### Production Source Code (`src/lib.rs`)

```rust
use std::fmt;
use std::io::{self, BufRead};
use serde::{Deserialize, Serialize};
use thiserror::Error;

// ============================================================================
// 1. DOMAIN MODELS & ERROR HIERARCHY
// ============================================================================

#[derive(Error, Debug)]
pub enum InspectorError {
    #[error("I/O failure during log ingestion: {0}")]
    Io(#[from] io::Error),

    #[error("Malformed telemetry record on line {line}: {details}")]
    ParseError {
        line: usize,
        details: String,
    },

    #[error("Serialization failure: {0}")]
    Serialization(#[from] serde_json::Error),
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "UPPERCASE")]
pub enum Severity {
    Info,
    Warn,
    Error,
    Fatal,
}

impl fmt::Display for Severity {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Info  => write!(f, "INFO"),
            Self::Warn  => write!(f, "WARN"),
            Self::Error => write!(f, "ERROR"),
            Self::Fatal => write!(f, "FATAL"),
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct LogRecord {
    pub timestamp: u64,
    pub severity: Severity,
    pub subsystem: String,
    pub message: String,
}

impl fmt::Display for LogRecord {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(
            f,
            "[{}] {:<5} [{}] {}",
            self.timestamp, self.severity, self.subsystem, self.message
        )
    }
}

// ============================================================================
// 2. BEHAVIORAL CONTRACT: THE LogSource TRAIT
// ============================================================================

pub trait LogSource: Send {
    /// Ingest the next record. Returns Ok(None) at end of stream.
    fn next_record(&mut self) -> Result<Option<LogRecord>, InspectorError>;
}

// Concrete File/Buffer Source (Static or Dynamic dispatch capable)
pub struct BufReaderSource<R: BufRead + Send> {
    reader: R,
    current_line: usize,
}

impl<R: BufRead + Send> BufReaderSource<R> {
    pub fn new(reader: R) -> Self {
        Self {
            reader,
            current_line: 0,
        }
    }
}

impl<R: BufRead + Send> LogSource for BufReaderSource<R> {
    fn next_record(&mut self) -> Result<Option<LogRecord>, InspectorError> {
        let mut raw_line = String::new();
        self.current_line += 1;

        let bytes_read = self.reader.read_line(&mut raw_line)?;
        if bytes_read == 0 {
            return Ok(None); // EOF
        }

        let trimmed = raw_line.trim();
        if trimmed.is_empty() {
            return self.next_record(); // Skip blank lines
        }

        // Expected format: TIMESTAMP|SEVERITY|SUBSYSTEM|MESSAGE
        let parts: Vec<&str> = trimmed.splitn(4, '|').collect();
        if parts.len() < 4 {
            return Err(InspectorError::ParseError {
                line: self.current_line,
                details: format!("Expected 4 pipe-delimited tokens, found {}", parts.len()),
            });
        }

        let timestamp: u64 = parts[0].parse().map_err(|_| InspectorError::ParseError {
            line: self.current_line,
            details: format!("Invalid epoch timestamp '{}'", parts[0]),
        })?;

        let severity = match parts[1].to_uppercase().as_str() {
            "INFO"  => Severity::Info,
            "WARN"  => Severity::Warn,
            "ERROR" => Severity::Error,
            "FATAL" => Severity::Fatal,
            other   => {
                return Err(InspectorError::ParseError {
                    line: self.current_line,
                    details: format!("Unknown severity level '{}'", other),
                })
            }
        };

        Ok(Some(LogRecord {
            timestamp,
            severity,
            subsystem: parts[2].to_string(),
            message: parts[3].to_string(),
        }))
    }
}

// ============================================================================
// 3. POLYMORPHIC AGGREGATOR ENGINE
// ============================================================================

pub struct TelemetryEngine {
    // Dynamic dispatch collection: accepts any LogSource implementation
    sources: Vec<Box<dyn LogSource>>,
}

impl TelemetryEngine {
    pub fn new() -> Self {
        Self { sources: Vec::new() }
    }

    pub fn add_source(&mut self, source: Box<dyn LogSource>) {
        self.sources.push(source);
    }

    /// Process all registered sources and export matching records as JSON.
    pub fn process_alerts_to_json(&mut self, min_severity: Severity) -> Result<Vec<String>, InspectorError> {
        let mut json_outputs = Vec::new();

        for source in &mut self.sources {
            while let Some(record) = source.next_record()? {
                let is_match = match min_severity {
                    Severity::Info  => true,
                    Severity::Warn  => record.severity != Severity::Info,
                    Severity::Error => record.severity == Severity::Error || record.severity == Severity::Fatal,
                    Severity::Fatal => record.severity == Severity::Fatal,
                };

                if is_match {
                    let json = serde_json::to_string(&record)?;
                    json_outputs.push(json);
                }
            }
        }

        Ok(json_outputs)
    }
}

// Static dispatch alternative for maximum single-source throughput
pub fn count_errors_fast<S: LogSource>(source: &mut S) -> Result<usize, InspectorError> {
    let mut count = 0;
    while let Some(record) = source.next_record()? {
        if record.severity == Severity::Error || record.severity == Severity::Fatal {
            count += 1;
        }
    }
    Ok(count)
}
```

### Application Entry Point (`src/main.rs`)

```rust
use anyhow::{Context, Result};
use log_inspector::{BufReaderSource, Severity, TelemetryEngine};
use std::io::Cursor;

fn main() -> Result<()> {
    // Initialize test telemetry data simulating two distinct inputs
    let source_a_data = "\
1700000001|INFO|auth|User admin authenticated successfully\n\
1700000002|WARN|network|Packet drop rate exceeded 2%\n\
1700000003|ERROR|database|Connection pool exhausted\n";

    let source_b_data = "\
1700000004|INFO|storage|Volume check passed\n\
1700000005|FATAL|kernel|Out of memory killer invoked\n";

    let source_a = BufReaderSource::new(Cursor::new(source_a_data));
    let source_b = BufReaderSource::new(Cursor::new(source_b_data));

    // Initialize the polymorphic engine
    let mut engine = TelemetryEngine::new();
    engine.add_source(Box::new(source_a));
    engine.add_source(Box::new(source_b));

    println!("Executing polymorphic telemetry aggregation...");

    // Filter for warnings and above, outputting structured JSON
    let alerts = engine
        .process_alerts_to_json(Severity::Warn)
        .context("Failed to aggregate alerts across registered sources")?;

    println!("Aggregated {} structured alerts:", alerts.len());
    for alert in alerts {
        println!("  {}", alert);
    }

    Ok(())
}
```

## 7. Diagnostic Deep Dive & Production Pitfalls

When transitioning to trait-based architectures, developers frequently encounter specific compiler diagnostics. Understanding these errors accelerates development.

### Compiler Diagnostic: `E0277` (Trait Bound Not Satisfied)

```text
error[E0277]: the trait bound `CustomSource: LogSource` is not satisfied
  --> src/main.rs:24:26
   |
24 |     engine.add_source(Box::new(source));
   |                       ^^^^^^^^^^^^^^^^ the trait `LogSource` is not implemented for `CustomSource`
   |
   = help: the following other types implement trait `LogSource`:
             BufReaderSource<R>
```

#### Root Cause and Remedy:

The compiler cannot pass a type where a trait is expected unless an explicit `impl Trait for Type` block exists. Unlike Python, matching all method names and arguments does not satisfy an interface contract. You must write the implementation block explicitly.

### Compiler Diagnostic: `E0038` (Trait Is Not Object-Safe)

```text
error[E0038]: the trait `LogSource` cannot be made into an object
 --> src/lib.rs:88:26
  |
88|     sources: Vec<Box<dyn LogSource>>,
  |                          ^^^^^^^^^ `LogSource` cannot be made into an object
  |
note: for a trait to be "object safe" it needs to satisfy a double condition: its methods must not have
      type parameters, and its methods must not return `Self`
```

#### Root Cause and Remedy:

If a trait method contains a generic type parameter (e.g., `fn process<T>(&self, val: T)`), the compiler would need an infinite number of vtable slots for every possible instantiation of `T`. To fix this:

- Remove generics from individual methods, using associated types or dynamic trait objects instead.
- Or mark non-object-safe methods with a `where Self: Sized` bound, which excludes those specific methods from the vtable while allowing the rest of the trait to remain object safe.

## 8. Looking Forward: Transitioning to Multi-Crate Architecture

With Chapter 3 complete, our telemetry pipeline possesses a clean, decoupled polymorphic core, streaming iteration capabilities, structured domain error typing with `thiserror`, contextual application reporting with `anyhow`, and compile-time serialization with `serde`.

However, as systems expand to incorporate relational databases, event buses, and network servers, keeping all types and implementations inside a single monolithic binary crate becomes unmaintainable. In **Chapter 4: Cargo Workspaces, Multi-Crate Monorepos, and Domain Modeling**, we dissect how to split this engine across isolated architectural crates, enforce compile-time domain invariants using the Type-State pattern, and establish clean workspace governance.