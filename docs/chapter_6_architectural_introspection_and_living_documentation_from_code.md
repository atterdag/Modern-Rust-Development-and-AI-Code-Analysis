---
title: "Chapter 6: Architectural Introspection and Living Documentation from Code"
aliases:
  - "Chapter 6"
description: "Treats source code as the authoritative architecture specification: executable doc-tests, compile-fail assertions, OpenAPI derived from types, dependency boundary linting and AST introspection with procedural macros."
type: "chapter"
chapter: 6
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
primary_domain: "Living Documentation"
reading_order: 8
previous: "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
next: "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
prerequisites:
  - "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
  - "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
recommended_prerequisites:
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
assumed_knowledge:
  - "Experience with CI pipelines"
  - "Basic familiarity with OpenAPI"
learning_objectives:
  - "Write executable documentation tests and compile-fail assertions"
  - "Derive OpenAPI specifications from Rust types with utoipa"
  - "Enforce dependency and licence boundaries with cargo-deny and Clippy configuration"
  - "Inspect code structure with procedural macros using syn and quote"
key_concepts:
  - "[[Abstract Syntax Tree]]"
  - "[[Cargo Workspace]]"
  - "[[Clippy]]"
  - "[[Compile-Fail Assertions]]"
  - "[[Doc-Tests]]"
  - "[[Living Documentation]]"
  - "[[OpenTelemetry]]"
  - "[[Software Bill of Materials]]"
  - "[[Workspace Inheritance]]"
technologies:
  - "rustdoc"
  - "utoipa"
  - "cargo-deny"
  - "clippy"
  - "syn"
  - "quote"
deliverable: "An automated documentation pipeline that generates living OpenAPI specifications and structural topology models during CI."
artifacts:
  - "telemetry-suite"
milestone_gate: "Gate 2: Architecture Mastery (after Chapter 6)"
learning_tracks:
  - "Track A: Full Systems Architecture"
  - "Track C: Formal Verification & Enterprise Governance"
external_resources:
  - "Rust for Rustaceans (Jon Gjengset)"
  - "Effective Rust (David Drysdale)"
tags:
  - "chapter"
  - "part-2"
---

# Chapter 6: Architectural Introspection and Living Documentation from Code

In enterprise systems engineering, the divergence between design documentation and running software represents one of the most persistent operational risks. External architecture diagrams, wiki specifications, and confluence records inevitably suffer from documentation drift: the moment an engineer updates a data structure, introduces an error path, or alters a network protocol without updating the corresponding wiki page, the documentation becomes active misinformation. In dynamically typed scripting ecosystems like Python or Perl, preventing this drift requires fragile runtime contract checkers, manual schema syncing scripts, or tedious pull-request audits.

Rust alters this dynamic fundamentally. Because the Rust compiler requires unambiguous type signatures, explicit dependency graphs, and exhaustive memory lifecycle boundaries, the codebase itself functions as a formal, machine-verifiable specification. Rather than maintaining architecture out-of-band, high-maturity engineering teams treat the compiler as an architectural truth engine.

By leveraging native toolchain capabilities such as `rustdoc`, executable documentation tests, compile-time schema derivation, static dependency boundary linters, and custom procedural macro introspection, teams can extract living architectural models directly from the source code. This chapter explores how to make complex multi-crate Rust workspaces entirely self-documenting and structurally self-verifying.

## 1. The Architecture Drift Dilemma and Code-as-Specification

In traditional software workflows, architectural documentation is treated as an external artifact created prior to implementation and updated retrospectively. This separation creates systemic failure modes across large engineering organizations.

When documentation is decoupled from the build artifact, three primary points of friction arise:

1. **Protocol and Schema Bit-Rot**: An engineer alters a field in an internal payload—for instance, changing an IP address representation from a string to an integer enum variant. The code compiles and passes unit tests, but downstream consumers relying on an unverified API document experience breaking contract failures.
2. **Untested Architectural Examples**: Code snippets embedded in documentation deteriorate over successive refactorings. When new engineers join a team or external services integrate with the platform, the published onboarding examples fail to compile against the latest crate releases.
3. **Hidden Architectural Leakage**: In large monorepos, module boundaries gradually erode. Developers under tight deadlines import private infrastructure utilities directly into pure domain logic crates, bypassing designated interface layers without triggering compiler warnings unless explicit boundaries are statically policed.

To eliminate these failure modes, modern Rust engineering grounds architectural documentation directly within the abstract syntax tree and the compilation pipeline. When an API contract or architectural boundary changes, either the documentation test fails to compile, or the schema generator immediately updates the living artifact during the build.

## 2. Production `rustdoc` Architecture and Executable Documentation Tests

Rust includes a first-class documentation generation engine, `rustdoc`, integrated directly into the standard toolchain via `cargo doc`. Unlike basic docstring parsers in scripting languages, `rustdoc` combines Markdown rendering, type hyperlinking, and a test harness that compiles and executes embedded code blocks.

### Inner Comments vs. Outer Comments

Rust documentation is parsed from two distinct comment syntaxes, each designed for a specific structural scope within the abstract syntax tree:

- **Outer Documentation (**`**///**`**)**: Applies to the AST node immediately following the comment. This is used for struct declarations, enum variants, trait definitions, and individual functions.
- **Inner Documentation (**`**//!**`**)**: Applies to the enclosing AST item, typically the parent module (`mod.rs`), crate root (`lib.rs`), or binary entry point (`main.rs`). This syntax is essential for high-level architectural exposition, module-level usage guides, and design rationale.

The following example demonstrates how to structure a crate root in our telemetry monorepo (`crates/telemetry-core/src/lib.rs`) to establish an architectural overview before exposing individual types:

```rust
//! # Telemetry Core Ingestion Engine
//!
//! The `telemetry-core` crate defines the foundational domain models and 
//! bounded-buffer ingestion pipelines for distributed log monitoring.
//!
//! ## Architectural Boundaries
//!
//! This crate enforces strict architectural isolation:
//! * **Pure Domain Modeling**: No native networking or database I/O is permitted here.
//! * **Deterministic Memory Bounds**: Ingestion pipelines operate strictly over 
//!   bounded queues to prevent memory exhaustion under backpressure.
//!
//! ## Core Pipeline Flow
//!
//! [ Raw Stream ] -> [ LogSource Trait ] -> [ IngestionPipeline ] -> [ Validated Batch ]
//!
//! ### Basic Ingestion Example
//!
//! ```rust
//! use telemetry_core::domain::{LogEntry, Severity};
//!
//! let entry = LogEntry::new(Severity::Critical, "auth-service", "Database timeout");
//! assert_eq!(entry.severity(), Severity::Critical);
//! ```

#![deny(missing_docs)]
#![warn(clippy::pedantic)]

pub mod domain;
pub mod pipeline;
```

By adding `#![deny(missing_docs)]` at the root of a library crate, the compiler rejects any build that introduces an undocumented public item, guaranteeing complete documentation coverage across public interfaces.

### Doc-Tests as Living Architectural Contracts

The most powerful capability of `rustdoc` is its integration with `cargo test`. Every code example written inside triple-backtick Markdown blocks within documentation comments is extracted, compiled into a standalone harness binary, and executed during `cargo test --doc`.

If an architectural refactoring alters a constructor argument, renames an enum variant, or modifies an error return type, the doc-test fails to compile. The documentation cannot lie about how the system works because the test runner treats code examples as integration test assertions.

#### Controlling Doc-Test Compilation with Attributes

Rust allows fine-grained control over how the documentation test runner treats code blocks:

|   |   |   |
|---|---|---|
|Attribute|Compiler Behavior|Primary Architectural Use Case|
|**Default (no attribute)**|Compiles and executes the snippet.|Standard functional examples and interface usage guides.|
|`**compile_fail**`|Asserts that the code snippet _fails_ to compile.|Demonstrating architectural guardrails and compile-time invariants (e.g., verifying that a Type-State transition cannot be bypassed).|
|`**no_run**`|Compiles the snippet but skips runtime execution.|Documenting operations with external side effects (e.g., formatting a disk or connecting to a production broker).|
|`**ignore**`|Skips both compilation and execution.|Pseudocode or snippets targeting architectures unsupported by the primary CI runner.|

The following implementation from our `telemetry-core` crate demonstrates both standard executable contracts and a `compile_fail` test that proves an architectural safety invariant:

```rust
pub mod pipeline {
    use crate::domain::LogEntry;

    /// A bounded, thread-safe ingestion buffer for incoming telemetry records.
    ///
    /// The buffer maintains a strict upper bound on memory consumption. Once capacity
    /// is saturated, incoming records are rejected with an explicit backpressure error.
    ///
    /// # Architectural Guarantees
    ///
    /// 1. **Thread Safety**: Implements `Send` and `Sync` across thread boundaries.
    /// 2. **Compile-Time Invariance**: Attempting to push an unvalidated record 
    ///    fails at compile time via the Type-State pattern.
    ///
    /// # Example
    ///
    /// ```rust
    /// use telemetry_core::pipeline::BoundedBuffer;
    /// use telemetry_core::domain::{LogEntry, Severity};
    ///
    /// let mut buffer = BoundedBuffer::with_capacity(10);
    /// let entry = LogEntry::new(Severity::Info, "api-gateway", "200 OK");
    ///
    /// assert!(buffer.try_push(entry).is_ok());
    /// assert_eq!(buffer.len(), 1);
    /// ```
    ///
    /// # Architectural Invariant: Unvalidated Records Rejected
    ///
    /// Raw unparsed byte slices cannot be pushed directly into the bounded pipeline:
    ///
    /// ```compile_fail
    /// use telemetry_core::pipeline::BoundedBuffer;
    ///
    /// let mut buffer = BoundedBuffer::with_capacity(10);
    /// // The following line causes a compile-time type mismatch error:
    /// buffer.try_push(b"RAW_UNPARSED_LOG_LINE");
    /// ```
    pub struct BoundedBuffer {
        storage: Vec<LogEntry>,
        capacity: usize,
    }

    impl BoundedBuffer {
        /// Creates a new buffer with an explicit maximum capacity.
        #[must_use]
        pub fn with_capacity(capacity: usize) -> Self {
            Self {
                storage: Vec::with_capacity(capacity),
                capacity,
            }
        }

        /// Attempts to push a validated log entry into the buffer.
        ///
        /// # Errors
        ///
        /// Returns an `Err(&'static str)` if the buffer has reached maximum capacity.
        pub fn try_push(&mut self, entry: LogEntry) -> Result<(), &'static str> {
            if self.storage.len() >= self.capacity {
                return Err("buffer capacity exceeded");
            }
            self.storage.push(entry);
            Ok(())
        }

        /// Returns the current number of queued records.
        #[must_use]
        pub fn len(&self) -> usize {
            self.storage.len()
        }

        /// Returns true if the buffer contains no records.
        #[must_use]
        pub fn is_empty(&self) -> bool {
            self.storage.is_empty()
        }
    }
}
```

#### Hiding Boilerplate with the `#` Marker

Real-world architectural examples often require imports, setup routines, or mock allocations that clutter the rendered documentation without adding pedagogical value. Lines prefixed with `#` in doc-tests are compiled and executed by `cargo test --doc`, but are completely hidden from the HTML rendered by `rustdoc`:

```rust
/// Processes a batch of telemetry records.
///
/// ```rust
/// # use telemetry_core::domain::{LogEntry, Severity};
/// # use telemetry_core::pipeline::BoundedBuffer;
/// # let mut buffer = BoundedBuffer::with_capacity(5);
/// # let entry = LogEntry::new(Severity::Warn, "auth", "Retry attempt 3");
/// buffer.try_push(entry)?;
/// # Ok::<(), &'static str>(())
/// ```
```

The rendered documentation displays only the essential line `buffer.try_push(entry)?;`, while the CI pipeline compiles and runs the complete, syntactically valid snippet.

## 3. Automated Schema Synthesis: OpenAPI and AsyncAPI from Pure Types

In distributed architectures, microservices must expose unambiguous interface contracts to other systems. Maintaining separate OpenAPI or AsyncAPI YAML specifications manually leads to synchronization failures. In Rust, we can derive standardized schema specifications directly from strongly typed domain structures using compile-time reflection.

### Deriving OpenAPI Specifications with `utoipa`

The `utoipa` crate provides procedural macros that inspect Rust structs, enums, and route handlers to synthesize complete OpenAPI 3.1 specifications. Because the schema is generated from the Rust types that execute the validation logic, the specification reflects implementation reality exactly.

Consider the domain models in our `telemetry-api` crate:

```rust
use serde::{Deserialize, Serialize};
use utoipa::{OpenApi, ToSchema};

/// Severity classification for distributed telemetry events.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize, ToSchema)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum SeverityLevel {
    /// Informational diagnostics that do not represent degraded performance.
    Info,
    /// Anomalous conditions that may indicate impending service degradation.
    Warn,
    /// Severe failures requiring automated remediation or human intervention.
    Critical,
}

/// Request payload submitted to the batch telemetry ingestion endpoint.
#[derive(Debug, Clone, Serialize, Deserialize, ToSchema)]
pub struct IngestionRequest {
    /// Unique identifier for the sending microservice instance.
    #[schema(example = "billing-worker-04")]
    pub source_id: String,
    
    /// Monotonically increasing UNIX epoch timestamp in milliseconds.
    #[schema(example = 1772412000000_i64)]
    pub timestamp_ms: i64,
    
    /// Event severity classification.
    pub severity: SeverityLevel,
    
    /// Structured event message payload.
    #[schema(example = "Payment gateway timed out after 3000ms")]
    pub payload: String,
}

/// Structured response emitted following successful ingestion.
#[derive(Debug, Clone, Serialize, Deserialize, ToSchema)]
pub struct IngestionResponse {
    /// Internal transaction identifier assigned to the ingestion batch.
    #[schema(example = "txn_89ab32c1")]
    pub transaction_id: String,
    
    /// Total count of successfully queued records.
    #[schema(example = 1)]
    pub accepted_count: usize,
}
```

We now tie these schemas to an OpenAPI document declaration using the `#[derive(OpenApi)]` macro:

```rust
use utoipa::OpenApi;

#[derive(OpenApi)]
#[openapi(
    paths(),
    components(
        schemas(SeverityLevel, IngestionRequest, IngestionResponse)
    ),
    tags(
        (name = "Telemetry Ingestion", description = "High-throughput log and metrics collector")
    ),
    info(
        title = "Enterprise Telemetry API",
        version = "1.0.0",
        description = "Living API contract derived directly from domain structs"
    )
)]
pub struct ApiDoc;
```

### Build-Time Schema Generation

Rather than executing a running server to query a dynamic `/swagger.json` endpoint, we can generate the OpenAPI specification directly to disk during the build process or through a dedicated verification binary.

Create a lightweight schema export binary at `crates/telemetry-api/src/bin/export_schema.rs`:

```rust
use std::fs::File;
use std::io::Write;
use std::path::Path;
use utoipa::OpenApi;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let schema_json = telemetry_api::ApiDoc::openapi().to_pretty_json()?;
    
    let output_path = Path::new("contracts/openapi.json");
    if let Some(parent) = output_path.parent() {
        std::fs::create_dir_all(parent)?;
    }
    
    let mut file = File::create(output_path)?;
    file.write_all(schema_json.as_bytes())?;
    
    println!("Successfully exported living contract to {:?}", output_path);
    Ok(())
}
```

In your CI pipeline, you can run `cargo run --bin export_schema` followed by `git diff --exit-code contracts/`. If a developer modifies a field in `IngestionRequest` without checking in the updated contract artifact, the CI runner halts the pipeline. The schema and the code are locked together by construction.

## 4. Architectural Guardrails: Static Dependency Linters and Boundary Auditing

A well-architected system is defined as much by what it forbids as what it enables. Over the lifecycle of a large Rust workspace, accidental dependencies introduce security vulnerabilities, unwanted binary bloat, and architectural layer inversion.

Three primary static tools police these boundaries:

1. `**cargo-deny**`: Enforces strict rules regarding crate licensing, banned dependencies, source provenance, and CVE vulnerability databases.
2. `**cargo-udeps**`: Detects and eliminates unused dependencies that silently slow compile times and complicate dependency graphs.
3. **Targeted Clippy Lints**: Restricts language features, forbidding anti-patterns like blocking synchronization primitives inside asynchronous crates.

### Enforcing Multi-Crate Architecture with `deny.toml`

The `cargo-deny` tool reads a root-level `deny.toml` file to enforce dependency policies across the entire workspace.

Below is an enterprise configuration establishing architectural firewalls for our monorepo:

```toml
# Root deny.toml

[graph]
# Reject crates that depend on duplicate versions of the same dependency
targets = [
    { triple = "x86_64-unknown-linux-gnu" },
]
all-features = true

[advisories]
# Enforce zero-tolerance for known security vulnerabilities
vulnerability = "deny"
unmaintained = "warn"

[licenses]
# Permit only enterprise-compliant permissive open-source licenses
allow = [
    "MIT",
    "Apache-2.0",
    "BSD-3-Clause",
]
confidence-threshold = 0.8

[bans]
# Forbid duplicate versions of core foundation crates
multiple-versions = "deny"
wildcards = "deny"

# Architectural Layer Violations
# Forbid pure domain crates from pulling in heavy asynchronous or network dependencies
deny = [
    # Ensure raw Tokio primitives cannot be pulled into pure domain logic
    { name = "tokio", wrappers = ["telemetry-infra", "telemetry-api"] },
    
    # Forbid abandoned or legacy serialization crates
    { name = "rustc-serialize", reason = "Superseded by serde" },
    
    # Ban blocking HTTP clients in async workspace services
    { name = "reqwest-blocking", reason = "Use async reqwest inside Tokio services" },
]
```

When a developer attempts to add `tokio` or a blocking network client to `telemetry-core`, running `cargo deny check bans` produces an immediate build failure, explaining the exact architectural constraint that was violated.

### Enforcing Architectural Code Conventions with `clippy.toml`

Clippy's configuration file (`clippy.toml`) allows teams to restrict specific types and functions across a workspace:

```toml
# clippy.toml

# Forbid direct usage of unmetered, unbounded standard library channels
disallowed-types = [
    { path = "std::sync::mpsc::channel", reason = "Use bounded tokio::sync::mpsc channels to prevent memory exhaustion" },
    { path = "std::sync::mpsc::sync_channel", reason = "Use bounded tokio::sync::mpsc channels for async consistency" },
]

# Forbid dangerous functions that bypass graceful degradation
disallowed-methods = [
    { path = "std::env::set_var", reason = "Process-wide environment mutation is unsound in multithreaded runtimes" },
]
```

## 5. Procedural Macros for Living Architectural Introspection

While tools like `rustdoc` and `utoipa` cover interfaces and documentation, complex distributed systems often require custom architectural models—such as dependency flowcharts, state-transition diagrams, and event bus topologies.

Using Rust's procedural macro system (`proc-macro2`, `syn`, and `quote`), we can create custom attributes that extract architectural metadata from the source code at compile time.

### Implementing `#[derive(ArchitecturalNode)]`

We will build a custom derive procedural macro that inspects our service structs and records their architectural boundaries and communication channels.

First, define the proc-macro crate `crates/telemetry-macros`:

```toml
# crates/telemetry-macros/Cargo.toml
[package]
name = "telemetry-macros"
version = "0.1.0"
edition = "2021"

[lib]
proc-macro = true

[dependencies]
syn = { version = "2.0", features = ["full", "extra-traits"] }
quote = "1.0"
proc-macro2 = "1.0"
```

In `crates/telemetry-macros/src/lib.rs`, implement the AST visitor:

```rust
use proc_macro::TokenStream;
use quote::quote;
use syn::{parse_macro_input, DeriveInput, LitStr};

/// Derives architectural introspection capabilities for a service node.
///
/// Inspects attributes of the form:
/// `#[node(layer = "Ingestion", downstream = "KafkaQueue")]`
#[proc_macro_derive(ArchitecturalNode, attributes(node))]
pub fn derive_architectural_node(input: TokenStream) -> TokenStream {
    let input = parse_macro_input!(input as DeriveInput);
    let struct_name = &input.ident;
    let struct_name_str = struct_name.to_string();

    let mut layer_name = "DefaultLayer".to_string();
    let mut downstream_target = "None".to_string();

    // Iterate through attributes looking for #[node(...)]
    for attr in &input.attrs {
        if attr.path().is_ident("node") {
            let _ = attr.parse_nested_meta(|meta| {
                if meta.path.is_ident("layer") {
                    let value: LitStr = meta.value()?.parse()?;
                    layer_name = value.value();
                    Ok(())
                } else if meta.path.is_ident("downstream") {
                    let value: LitStr = meta.value()?.parse()?;
                    downstream_target = value.value();
                    Ok(())
                } else {
                    Err(meta.error("unrecognized node attribute parameter"))
                }
            });
        }
    }

    // Synthesize an introspection trait implementation
    let expanded = quote! {
        impl #struct_name {
            /// Returns the formal architectural layer for this component.
            pub const fn architectural_layer() -> &'static str {
                #layer_name
            }

            /// Returns the primary downstream dependency target.
            pub const fn downstream_target() -> &'static str {
                #downstream_target
            }

            /// Emits a structured diagram fragment representing this node.
            pub fn mermaid_node_fragment() -> String {
                format!(
                    "    subgraph {}\n        {}[{}]\n    end\n    {} --> {}",
                    #layer_name,
                    #struct_name_str,
                    #struct_name_str,
                    #struct_name_str,
                    #downstream_target
                )
            }
        }
    };

    TokenStream::from(expanded)
}
```

### Applying the Macro to Domain Components

Now, consumer crates can annotate their operational structs with architectural metadata:

```rust
use telemetry_macros::ArchitecturalNode;

#[derive(ArchitecturalNode)]
#[node(layer = "IngestionLayer", downstream = "PartitionedBuffer")]
pub struct HttpStreamReceiver {
    port: u16,
}

#[derive(ArchitecturalNode)]
#[node(layer = "StorageLayer", downstream = "PostgresTelemetryCluster")]
pub struct DatabaseSinkWorker {
    connection_pool_size: usize,
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn verify_architectural_metadata() {
        assert_eq!(HttpStreamReceiver::architectural_layer(), "IngestionLayer");
        assert_eq!(HttpStreamReceiver::downstream_target(), "PartitionedBuffer");

        let diagram = HttpStreamReceiver::mermaid_node_fragment();
        assert!(diagram.contains("subgraph IngestionLayer"));
        assert!(diagram.contains("HttpStreamReceiver --> PartitionedBuffer"));
    }
}
```

By querying these associated methods during test execution, the workspace can assemble complete system topology maps directly from the compiled binaries, guaranteeing that any change to a service's downstream targets is reflected in the generated system diagram.

## 6. End-to-End Implementation: The Self-Documenting Telemetry Workspace

We now integrate these techniques into a production workspace pipeline. The goal is an automated CI/CD workflow that validates documentation, enforces architectural boundaries, checks API contracts, and outputs living specifications on every commit.

### Workspace Directory Layout

```
telemetry-platform/
├── Cargo.toml                  # Monorepo workspace configuration
├── deny.toml                   # Boundary, license, and ban rules
├── clippy.toml                 # Forbidden types and unsafe calls
├── contracts/
│   └── openapi.json            # Living API contract artifact
├── crates/
│   ├── telemetry-core/         # Pure domain logic & bounded pipelines
│   │   ├── Cargo.toml
│   │   └── src/lib.rs
│   ├── telemetry-api/          # REST/gRPC interfaces & OpenAPI schema
│   │   ├── Cargo.toml
│   │   └── src/
│   │       ├── lib.rs
│   │       └── bin/export_schema.rs
│   └── telemetry-macros/       # Architectural introspection derive macros
│       ├── Cargo.toml
│       └── src/lib.rs
```

### The Continuous Architectural Verification Pipeline

In your project's CI configuration (such as GitHub Actions or GitLab CI), architectural verification is organized into sequential static stages:

```bash
#!/usr/bin/env bash
set -euo pipefail

echo "=== 1. Enforcing Crate Boundary and Dependency Rules ==="
cargo deny --all-features check

echo "=== 2. Static Architectural Linting with Clippy ==="
cargo clippy --workspace --all-targets -- -D warnings

echo "=== 3. Executing Unit and Living Documentation Tests ==="
# Compiles and validates all embedded Markdown code snippets
cargo test --workspace --doc

echo "=== 4. Verifying API Contract Synchronization ==="
# Export the latest schema from code types
cargo run --bin export_schema

# Check if the generated schema matches the committed contract artifact
if ! git diff --quiet contracts/openapi.json; then
    echo "ERROR: Architectural Drift Detected!"
    echo "The OpenAPI contract in contracts/openapi.json does not match the current code."
    echo "Run 'cargo run --bin export_schema' and commit the updated contract."
    exit 1
fi

echo "=== 5. Building Self-Contained Living Documentation ==="
# Generates cross-linked HTML documentation for all internal crates
RUSTDOCFLAGS="--enable-index-page -Zunstable-options" cargo doc --workspace --no-deps

echo "All architectural invariants and living documentation verified successfully!"
```

## 7. Summary Checklist for Living Systems Documentation

When establishing architectural introspection across enterprise Rust projects, review your workspace against the following operational standards:

|   |   |   |
|---|---|---|
|Architectural Domain|Implementation Technique|Failure Mode Prevented|
|**Interface Contracts**|Compile-time derivation via `utoipa` / `schemars`.|Client integration failures caused by stale OpenAPI/AsyncAPI YAML specifications.|
|**API Code Examples**|Executable Markdown snippets via `cargo test --doc`.|Bit-rot in onboarding documentation and invalid code samples following refactorings.|
|**Layer Invariants**|Negative compile tests using `compile_fail`.|Accidental regressions where invalid states or unvalidated inputs compile successfully.|
|**Crate Boundaries**|Dependency ban matrices using `deny.toml`.|Architectural layer inversion (e.g., domain crates directly importing network/DB libraries).|
|**Coding Standards**|Disallowed types and methods via `clippy.toml`.|Uncontrolled use of unbounded channels or unsound process mutations in concurrent contexts.|
|**System Topology**|Custom AST derive macros via `syn` and `quote`.|Stale system architecture diagrams drifting from real code dependencies.|

By shifting architectural documentation from passive external wikis into active compile-time components, Rust transforms documentation from an administrative chore into an automated, verifiable guarantee of system integrity.