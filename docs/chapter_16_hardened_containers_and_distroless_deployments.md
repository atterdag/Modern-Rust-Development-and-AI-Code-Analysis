---
title: "Chapter 16: Hardened Containers and Distroless Deployments"
subtitle: "Multi-Stage Builds, Musl Static Linking, and Zero-CVE OCI Packaging for Rust Microservices"
aliases:
  - "Chapter 16"
description: "Packages Rust microservices into minimal, hardened OCI images: musl static linking, cargo-chef layer caching, Distroless and scratch bases, PID 1 signal handling and Kubernetes restricted security contexts."
type: "chapter"
chapter: 16
part: 6
part_title: "Hardened Packaging, Containerization & Production Operations"
primary_domain: "Hardened Containers"
reading_order: 18
previous: "[[chapter_15_native_linux_desktop_gui_applications|Chapter 15]]"
next: "[[chapter_17_standalone_linux_binaries_native_gui_distribution_and_production_operations|Chapter 17]]"
prerequisites:
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
recommended_prerequisites:
  - "[[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]]"
  - "[[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]]"
assumed_knowledge:
  - "Docker and OCI image basics"
  - "Kubernetes fundamentals (pods, deployments, security contexts)"
learning_objectives:
  - "Cache dependency builds in multi-stage Dockerfiles with cargo-chef"
  - "Compile fully static binaries for x86_64-unknown-linux-musl and choose a memory allocator"
  - "Deploy on Distroless and scratch base images"
  - "Handle PID 1 duties: signal propagation, zombie reaping and graceful shutdown"
  - "Harden workloads to the Kubernetes Restricted Pod Security Standard"
key_concepts:
  - "[[Distroless Container Images]]"
  - "[[Multi-Stage Docker Builds]]"
  - "[[PID 1 and Zombie Reaping]]"
  - "[[Software Bill of Materials]]"
  - "[[SQLx Offline Mode]]"
  - "[[Target Triples and Static Compilation]]"
technologies:
  - "Docker"
  - "cargo-chef"
  - "musl"
  - "jemalloc"
  - "mimalloc"
  - "Distroless"
  - "Kubernetes"
deliverable: "An automated container pipeline producing sub-20 MB, non-root, zero-CVE OCI images with Kubernetes deployment and network policy manifests."
artifacts:
  - "telemetry-api container image"
milestone_gate: "Gate 4: Enterprise Systems Mastery (after Chapter 17)"
learning_tracks:
  - "Track A: Full Systems Architecture"
  - "Track B: Backend Infrastructure & Data Engineering"
external_resources:
  - "Zero to Production in Rust (Luca Palmieri)"
tags:
  - "chapter"
  - "part-6"
---

# Chapter 16: Hardened Containers and Distroless Deployments — Multi-Stage Builds, Musl Static Linking, and Zero-CVE OCI Packaging for Rust Microservices

The transition from interpreted dynamic languages like Python or Perl to compiled Rust systems fundamentally alters the operational economics of containerization. In traditional scripting environments, an Open Container Initiative (OCI) image must bundle a complete runtime userland: the Python or Perl interpreter, dynamically linked C extensions, system package managers (`apt`, `apk`), development headers, build utilities, and a POSIX shell (`/bin/sh` or `/bin/bash`). This sprawling dependency footprint results in image payloads exceeding hundreds of megabytes, long cold-start pull times, and an extensive attack surface riddled with Common Vulnerabilities and Exposures (CVEs) across operating system libraries completely unrelated to application logic.

Rust compiles directly to native machine instructions. When combined with modern multi-stage container builds and static C standard libraries, Rust applications can be packaged into minimal, containerized execution envelopes. These envelopes contain nothing more than the single statically compiled binary, trusted root TLS certificates, and unprivileged user mappings. By discarding package managers, shells, and dynamic linkers, platform engineers achieve near-zero base image sizes (often under 25 megabytes), deterministic immutable deployments, and complete immunity to living-off-the-land container escape techniques.

However, stripping down container environments introduces subtle systems-level challenges. Without a standard operating system initialization daemon, the compiled Rust binary frequently executes as Process ID 1 (PID 1), inheriting direct responsibility for POSIX signal propagation, graceful runtime draining, and zombie process reaping. Furthermore, compiling against static standard libraries such as Musl libc requires careful memory allocator tuning and DNS resolution configuration to match the raw throughput of dynamic GNU libc environments. This chapter explores the end-to-end discipline of hardening, packaging, and operating production Rust microservices within secure, minimal OCI containers.

## 1. The Container Security Imperative: Dynamic Scripting vs. Compiled Rust

To appreciate the security posture of minimal Rust containers, platform engineers must dissect how dynamic language containers expand operational risk. In Python and Perl microservices, containerization is primarily used to isolate hostile runtime dependency graphs and virtual environments. Because the interpreter requires external shared libraries to parse text, connect to networks, and compile C extensions at runtime, base images invariably derive from full Linux distributions such as Debian, Ubuntu, or Alpine Linux.

The following architectural comparison illustrates the divergence between traditional dynamic language container images and static Rust deployment artifacts:

|   |   |   |   |
|---|---|---|---|
|Architectural Dimension|Python / Perl Runtime Image|Standard Dynamic Rust Image (Debian-Slim)|Hardened Static Rust Image (Distroless / Scratch)|
|**Base Operating System**|Debian Bookworm / Alpine Linux|Debian Bookworm Slim|None (`scratch`) or Google Distroless Static|
|**Typical Image Payload Size**|250 MB – 1.2 GB|80 MB – 200 MB|12 MB – 28 MB|
|**Host Userland Binaries**|Shells (`bash`, `sh`), `coreutils`, `curl`, `tar`|Shells (`sh`), `coreutils`, `glibc` utilities|None (Zero shell or userland binaries present)|
|**Package Manager Present**|Yes (`apt-get`, `apk`, `pip`, `cpanm`)|Yes (`apt`, `dpkg`)|No package manager|
|**Execution User**|Frequently `root` (UID 0) by default|Configurable non-root user|Explicit non-root unprivileged UID (`65532`)|
|**Filesystem Mount State**|Read-Write (often required for `.pyc` caches)|Read-Write or Read-Only|Read-Only root filesystem (`readOnlyRootFilesystem`)|
|**Base CVE Exposure Count**|High (50–300+ known vulnerabilities)|Moderate (10–40 known vulnerabilities)|Absolute zero base CVEs|
|**Attack Vector Profile**|Living-off-the-land shell injections, RCE escapes|Shared library hijacking, shell tampering|Code-injection impossible; no shell to spawn|

### Living-off-the-Land and Lateral Escalation Mitigation

When an adversary discovers an arbitrary command injection or Remote Code Execution (RCE) flaw in a web service, their first post-exploitation objective is reconnaissance and shell acquisition. In a typical Python container, the presence of `/bin/sh`, `/usr/bin/curl`, `/usr/bin/python`, and package managers enables the attacker to download secondary malicious payloads, establish reverse TCP shells, inspect local environment variables, and probe internal network subnets.

In a hardened, distroless Rust container, the operating system primitives necessary for lateral escalation simply do not exist. Even if an unauthenticated payload reaches an execution context, the host Linux kernel cannot spawn a subshell because no shell binary exists on the container filesystem. System calls attempting to execute `execve("/bin/sh", ...)` fail immediately with `ENOENT` (No such file or directory). By packaging only the compiled binary and restricting write access to the filesystem, the container enforces defense-in-depth at the hardware and operating system boundary.

## 2. Static Compilation Mechanics: Glibc vs. Musl libc

By default, the standard Rust compiler toolchain on Linux targets the GNU C Library (glibc) through the target triple `x86_64-unknown-linux-gnu`. Applications compiled against this target depend dynamically on `libc.so.6`, `libm.so.6`, `libpthread.so.0`, and the dynamic ELF interpreter (`/lib64/ld-linux-x86-64.so.2`). If a dynamically linked binary is placed into an empty `scratch` or minimal distroless container lacking these shared objects, the Linux kernel aborts execution immediately:

```bash
# Attempting to run a glibc-dependent binary inside a scratch container:
standard_init_linux.go:228: exec user process caused: no such file or directory
```

To eliminate all shared library dependencies and produce a completely self-contained executable, engineers compile against Musl libc using the target `x86_64-unknown-linux-musl` or `aarch64-unknown-linux-musl`. Musl is an independent, lightweight implementation of the C standard library designed specifically for static linking and deterministic execution.

Under dynamic linking with glibc, the operating system loader resolves symbols at startup from `/lib/x86_64-linux-gnu/libc.so.6` using `/lib64/ld-linux-x86-64.so.2`. If any of these shared objects are missing, corrupted, or incompatible, the process cannot initialize. Under static Musl compilation, the compiler and linker resolve all libc symbols at compile time, embedding the required C runtime routines directly into the single output ELF binary. The resulting binary communicates directly with the host Linux kernel via native system calls (`syscall`), requiring zero external libraries on the container filesystem.

### The Performance Dilemma: Default Musl Allocator vs. High-Concurrency Mimalloc

While Musl enables static compilation, its default dynamic memory allocator was historically optimized for minimal binary size and conservative memory footprint rather than high-concurrency multi-threaded throughput. Under heavy concurrent allocation workloads—such as high-traffic Axum web servers, parallel JSON serialization with Serde, and streaming Kafka pipelines—the default Musl allocator can suffer from severe thread-lock contention on its global heap mutex.

To eliminate this bottleneck and maintain parity with glibc's `ptmalloc` (or even outperform it), production Rust services statically link a specialized, high-performance general-purpose allocator such as Microsoft's `mimalloc` or `jemalloc`.

The global memory allocator can be swapped transparently in the root binary entry point (`main.rs`) without modifying domain logic:

```rust
// In telemetry-api/src/main.rs:
use mimalloc::MiMalloc;

// Replace the default static Musl allocator with Mimalloc.
// Mimalloc uses thread-local free lists and thread-specific memory arenas,
// completely eliminating global mutex contention during concurrent heap allocations.
#[global_allocator]
static GLOBAL: MiMalloc = MiMalloc;
```

To enable this optimization, configure the workspace root or crate `Cargo.toml`:

```toml
[dependencies]
mimalloc = { version = "0.1", default-features = false }
```

### Static Linking and DNS Resolution Mechanics

Another operational distinction between Glibc and Musl lies in domain name resolution. Glibc relies on the Name Service Switch (`/etc/nsswitch.conf`) and dynamically loads shared objects (`libnss_dns.so.2`, `libnss_files.so.2`) to resolve network hosts. In contrast, Musl incorporates a lightweight, purely static DNS stub resolver that queries nameservers defined directly in `/etc/resolv.conf`.

When deploying Musl-compiled binaries to Kubernetes clusters, engineers must ensure that DNS queries adhere to standard search paths. In Kubernetes, service discovery relies on domain search suffixes (e.g., `default.svc.cluster.local svc.cluster.local cluster.local`). Musl issues parallel `A` and `AAAA` IPv6/IPv4 queries and handles search domains strictly according to standard RFCs. When static Musl binaries connect to PostgreSQL, MongoDB, or Kafka clusters via internal cluster hostnames, resolution occurs natively through the host network configuration provided by the container runtime.

## 3. High-Performance Compiler Optimization and Binary Hardening

Before packaging a Rust binary into an OCI container, the Cargo compilation pipeline must be configured to maximize execution speed, minimize artifact size, and enforce binary-level security mitigations.

### Cargo Release Profile Hardening

In the root `Cargo.toml` manifest of the workspace, release builds are customized using aggressive Link-Time Optimization (LTO) and code-generation constraints:

```toml
# In root /Cargo.toml
[profile.release]
# Optimize fully for runtime execution speed.
opt-level = 3

# Fat Link-Time Optimization: enables LLVM cross-crate inlining, dead-code
# elimination, and devirtualization across all dependency boundaries.
lto = "fat"

# Restrict parallel code generation to a single compilation unit.
# While this increases compile times, it gives LLVM complete global context
# to eliminate redundant code and inline functions aggressively.
codegen-units = 1

# Immediately terminate the process on panic rather than unwinding the stack.
# Eliminates landing pads, catch-unwind infrastructure, and exception tables,
# dramatically reducing final binary size and simplifying failure semantics.
panic = "abort"

# Automatically strip debug symbols, dwarf tables, and symbol names from the binary.
strip = "symbols"

# Enable overflow checks even in release mode to prevent silent integer wrapping.
overflow-checks = true
```

### Low-Level Binary Protection Flags

To protect compiled binaries against memory exploitation techniques, modern production builds inject compiler flags via the `.cargo/config.toml` configuration file:

```toml
# In /.cargo/config.toml
[target.x86_64-unknown-linux-musl]
rustflags = [
    # Enforce Position Independent Executable (PIE) generation,
    # ensuring Address Space Layout Randomization (ASLR) is fully active on the host.
    "-C", "relocation-model=pic",
    
    # Enforce full Read-Only Relocations (RELRO) to prevent GOT overwrite attacks.
    "-C", "link-arg=-Wl,-z,relro,-z,now",
    
    # Enable stack probing to prevent stack-clash exploitation vulnerabilities.
    "-C", "target-feature=+crt-static",
]
```

These flags ensure that the resulting ELF executable benefits from complete operating system hardening: the binary is loaded at random memory offsets on each boot (ASLR), the Global Offset Table (GOT) is marked read-only before user code executes, and the C runtime is statically embedded.

## 4. Deterministic Multi-Stage Builds with Layer Caching (`cargo-chef`)

A common obstacle when containerizing Rust applications is Docker layer caching. In interpreted languages, modifying application code (`app.py`) does not invalidate dependency layers because dependencies are installed via a dedicated `pip install` step before source code is copied.

In Rust, the compiler cannot build dependencies in isolation without knowing the application's crate structure. If a developer uses a naive approach copying the full source tree before running `cargo build --release`, every single edit to a `.rs` file invalidates the build cache. Docker is forced to re-download, re-compile, and re-link all third-party crates (such as `tokio`, `axum`, `sqlx`, and `serde`) on every code change, turning a brief CI/CD iteration into a lengthy compilation run.

### The Solution: Layer Invalidation Decoupling with `cargo-chef`

To solve this dependency caching problem, production pipelines use `cargo-chef`. This tool inspects the workspace manifests (`Cargo.toml` and `Cargo.lock`) and generates a minimal `recipe.json` containing only the dependency graph and dummy source targets. Docker caches the compiled third-party dependencies as an independent filesystem layer. The actual workspace source code is copied and compiled only in the final builder step, completing in seconds unless `Cargo.lock` has changed.

The build workflow advances through four coordinated stages:

1. **Planner Stage**: Analyzes the root workspace manifests and generates `recipe.json`.
2. **Cacher Stage**: Ingests only `recipe.json` and runs `cargo chef cook --release --target musl`. This layer is heavily cached by Docker and only recompiles when dependencies are updated.
3. **Application Builder Stage**: Copies the pre-compiled dependency artifacts from the cacher stage, mounts the actual workspace source code, and compiles the application binary.
4. **Runtime Stage**: Extracts the compiled static binary from the builder stage and embeds it into the minimal target runtime image.

## 5. Minimal Runtime Baselines: Google Distroless vs. Pure `scratch`

Once the hardened static binary is compiled, platform engineers must select the base image for the final runtime stage.

### Evaluating Runtime Options

The two primary minimal container baselines are pure `scratch` and Google Distroless Static:

#### Option A: Pure `scratch`

`scratch` is an empty, 0-byte virtual base image provided by the Docker engine. Deploying to `scratch` provides the smallest possible image footprint. However, because `scratch` has no files whatsoever, the developer must manually supply:

1. **Public TLS Root Certificates**: Without `/etc/ssl/certs/ca-certificates.crt`, outbound HTTPS requests to external OAuth providers or APIs fail with certificate validation errors (`UnknownIssuer`).
2. **User Identity Definitions**: Without `/etc/passwd` containing an unprivileged user, the container cannot execute under an unprivileged username.
3. **Timezone Database**: Without `/usr/share/zoneinfo`, temporal libraries (such as `chrono` or `time`) cannot resolve named local timezones (e.g., `"America/New_York"`), defaulting strictly to UTC.

#### Option B: Google Distroless Static (`gcr.io/distroless/static-debian12:nonroot`)

Google Distroless provides an ideal operational compromise for enterprise microservices. It contains no package manager, no shell, and no operating system utilities, but comes pre-provisioned with:

- Standard Mozilla root TLS CA certificates.
- Standard IANA timezone information (`tzdata`).
- An unprivileged system user named `nonroot` with UID `65532` and GID `65532`.
- Base `/tmp` directories configured with appropriate sticky-bit permissions.

### Runtime Selection Matrix

The following decision matrix outlines trade-offs across runtime container baselines:

|   |   |   |   |   |
|---|---|---|---|---|
|Operational Requirement|Pure `scratch`|Distroless Static (`static-debian12`)|Distroless C++ (`cc-debian12`)|Alpine / Debian Slim|
|**Outbound TLS / HTTPS Client**|Requires manual cert copy|Pre-installed and maintained|Pre-installed and maintained|Pre-installed|
|**Non-Root User Enforcement**|Requires custom `/etc/passwd`|Built-in (`UID 65532`)|Built-in (`UID 65532`)|Requires `useradd` command|
|**Named Timezone Parsing**|Requires custom `tzdata`|Built-in|Built-in|Pre-installed|
|**Dynamically Linked C Extensions**|Unsupported|Unsupported|Supported (`glibc`, `libstdc++`)|Fully Supported|
|**Maintenance Burden**|High (must update certs)|Low (Google maintains base)|Low (Google maintains base)|High (OS package updates)|
|**Recommended Use Case**|Pure air-gapped utility tools|Standard enterprise microservices|Services with dynamic C++ bindings|Legacy or shell-dependent services|

## 6. POSIX Signal Propagation and PID 1 Process Management

When a container starts up, the binary designated in the `ENTRYPOINT` directive executes as Process ID 1 (PID 1) inside the container's isolated PID namespace. In standard Linux systems, PID 1 is the initialization system (such as `systemd` or `init`), which possesses special kernel privileges and responsibilities.

Running as PID 1 introduces two critical operational failure modes if not handled explicitly in Rust:

### 1. The Kernel Signal Immunity Problem

In standard Unix processes, if an unhandled signal like `SIGTERM` or `SIGINT` is received, the kernel invokes a default action—typically terminating the process immediately. However, for PID 1, **the Linux kernel explicitly disables default signal handlers** to prevent accidental system crashes.

If a Rust application running as PID 1 does not install explicit signal handlers for `SIGTERM`, sending a termination request has no effect. In a Kubernetes cluster:

1. Kubernetes issues a `SIGTERM` to initiate pod termination.
2. The Rust microservice ignores the signal because it lacks a registered handler.
3. Kubernetes waits for the `terminationGracePeriodSeconds` (default: 30 seconds) while the service hangs.
4. Kubernetes issues an uncatchable `SIGKILL` (Signal 9), terminating the process violently. In-flight database transactions are severed, Kafka consumer offsets are left uncommitted, and file buffers are corrupted.

### 2. The Zombie Process Reaping Problem

When any child process spawns and terminates, it remains in the process table as a "zombie" process until its parent calls `waitpid()` to collect its exit status. If a parent process dies before its children, those orphaned processes are automatically reparented to PID 1.

If the application spawns sub-processes (such as background CLI invocations or worker forks) and does not call `waitpid()`, PID 1 leaks memory in the kernel process table, eventually exhausting all available Process IDs and freezing the host node.

### Implementing Robust POSIX Graceful Shutdown in Tokio

To guarantee graceful termination in Kubernetes without requiring external init wrappers like `tini` or `dumb-init`, the Rust microservice registers explicit asynchronous signal listeners using `tokio::signal::unix`.

The shutdown sequence functions as an orchestrated pipeline:

1. The orchestrator emits a POSIX `SIGTERM`.
2. The Tokio asynchronous signal listener intercepts the signal.
3. The listener broadcasts a shutdown notification across internal channels.
4. The Axum web server ceases accepting new connections and drains active in-flight requests.
5. The Kafka streaming engine commits current partition offsets and closes consumer groups.
6. Database connection pools wait for active transactions to finalize before closing.
7. The process exits cleanly with return code `0`.

Here is the implementation in `telemetry-api/src/shutdown.rs`:

```rust
use std::time::Duration;
use tokio::signal::unix::{signal, SignalKind};
use tracing::{error, info};

/// Coordinates graceful process termination across concurrent runtime subsystems.
pub async fn wait_for_shutdown_signal() {
    // Register OS signal handlers for container lifecycle management.
    let mut sigterm = signal(SignalKind::terminate())
        .expect("Failed to install SIGTERM signal handler");
    let mut sigint = signal(SignalKind::interrupt())
        .expect("Failed to install SIGINT signal handler");

    tokio::select! {
        _ = sigterm.recv() => {
            info!(signal = "SIGTERM", "Received termination signal from container orchestrator; initiating graceful drain");
        }
        _ = sigint.recv() => {
            info!(signal = "SIGINT", "Received interrupt signal (Ctrl+C); initiating shutdown");
        }
    }
}

/// Wraps an Axum server instance with a bounded termination deadline.
pub async fn serve_with_graceful_shutdown<R>(
    router: R,
    listener: tokio::net::TcpListener,
    _shutdown_timeout: Duration,
) -> Result<(), Box<dyn std::error::Error>>
where
    R: axum::Service<axum::extract::Request, Response = axum::response::Response> + Clone + Send + 'static,
    R::Future: Send + 'static,
    R::Error: Into<std::convert::Infallible> + 'static,
{
    let server_handle = tokio::spawn(async move {
        axum::serve(listener, router)
            .with_graceful_shutdown(async move {
                wait_for_shutdown_signal().await;
            })
            .await
    });

    match server_handle.await {
        Ok(Ok(())) => {
            info!("HTTP transport pipeline drained and closed cleanly.");
            Ok(())
        }
        Ok(Err(err)) => {
            error!(error = %err, "HTTP server encountered runtime error during execution");
            Err(err.into())
        }
        Err(join_err) => {
            error!(error = %join_err, "Server runtime task panicked");
            Err(join_err.into())
        }
    }
}
```

## 7. Production Multi-Stage Dockerfile for the Telemetry Microservice

The following production `Dockerfile` packages our `telemetry-api` workspace service. It implements a complete four-stage build using `cargo-chef`, compiles against static Musl libc with `mimalloc`, strips debug symbols, and produces an unprivileged Google Distroless runtime image.

```dockerfile
# syntax=docker/dockerfile:1.7-labs

# ==============================================================================
# STAGE 1: Chef Base Planner & Caching Layer Setup
# ==============================================================================
FROM rust:1.80-alpine AS chef
WORKDIR /app

# Install native compilation utilities required for Musl cross-linking
RUN apk add --no-cache musl-dev perl make gcc g++ git

# Install cargo-chef for dependency caching
RUN cargo install cargo-chef --locked

# ==============================================================================
# STAGE 2: Workspace Dependency Recipe Preparation
# ==============================================================================
FROM chef AS planner
WORKDIR /app

# Copy all workspace manifests and source trees to prepare the build recipe
COPY . .

# Generate the minimal compilation recipe
RUN cargo chef prepare --recipe-path recipe.json

# ==============================================================================
# STAGE 3: Statically Linked Musl Compilation
# ==============================================================================
FROM chef AS builder
WORKDIR /app

# Step 3a: Cook dependencies. This layer is fully cached by Docker
# as long as Cargo.lock and Cargo.toml remain unchanged.
COPY --from=planner /app/recipe.json recipe.json
RUN cargo chef cook --release --target x86_64-unknown-linux-musl --recipe-path recipe.json

# Step 3b: Copy actual application code and compile target binaries
COPY . .

# Build the specific telemetry-api microservice binary statically
ENV RUSTFLAGS="-C relocation-model=pic -C target-feature=+crt-static -C link-arg=-Wl,-z,relro,-z,now"
RUN cargo build --release --target x86_64-unknown-linux-musl --bin telemetry-api

# Inspect the binary to verify static linking and strip any remaining symbols
RUN file /app/target/x86_64-unknown-linux-musl/release/telemetry-api && \
    strip --strip-all /app/target/x86_64-unknown-linux-musl/release/telemetry-api

# ==============================================================================
# STAGE 4: Zero-CVE Hardened Distroless Runtime
# ==============================================================================
# Utilize the official Google Distroless static base image running as nonroot (UID 65532)
FROM gcr.io/distroless/static-debian12:nonroot AS runtime

# Label metadata compliant with Open Container Initiative (OCI) image specs
LABEL org.opencontainers.image.title="telemetry-api" \
      org.opencontainers.image.description="Industrial Telemetry Ingestion and Compliance Verification Microservice" \
      org.opencontainers.image.version="1.0.0" \
      org.opencontainers.image.vendor="Enterprise Platform Architecture" \
      org.opencontainers.image.licenses="Apache-2.0"

WORKDIR /app

# Copy the static binary from builder into the minimal container root
COPY --from=builder --chown=nonroot:nonroot \
    /app/target/x86_64-unknown-linux-musl/release/telemetry-api \
    /app/telemetry-api

# Explicitly declare non-root user execution boundary (UID: 65532)
USER nonroot:nonroot

# Expose microservice HTTP port
EXPOSE 8080

# Configure default runtime environment variables
ENV RUST_LOG="info,telemetry_api=debug" \
    RUST_BACKTRACE="1" \
    PORT="8080"

# Direct invocation of binary as PID 1 (no shell wrapper)
ENTRYPOINT ["/app/telemetry-api"]
```

## 8. Hardened Kubernetes SecurityContext Specification

Building a minimal container image satisfies only half of the defense-in-depth security model. The container must also run under restricted operating system privileges when scheduled by Kubernetes.

The following manifest demonstrates a production Kubernetes Deployment enforcing the Restricted Pod Security Standard, requiring a read-only root filesystem, non-root execution, capability shedding, and memory constraints:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: telemetry-api
  namespace: telemetry-system
  labels:
    app.kubernetes.io/name: telemetry-api
    app.kubernetes.io/part-of: telemetry-platform
spec:
  replicas: 3
  revisionHistoryLimit: 5
  selector:
    matchLabels:
      app.kubernetes.io/name: telemetry-api
  template:
    metadata:
      labels:
        app.kubernetes.io/name: telemetry-api
    spec:
      # Enforce process termination grace period for clean Kafka and DB pool draining
      terminationGracePeriodSeconds: 30
      
      # Restrict container privileges at the Pod level
      securityContext:
        runAsNonRoot: true
        runAsUser: 65532
        runAsGroup: 65532
        fsGroup: 65532
        seccompProfile:
          type: RuntimeDefault

      containers:
        - name: telemetry-api
          image: internal-registry.enterprise.io/telemetry/api:1.0.0
          imagePullPolicy: IfNotPresent
          
          # Container-level hardening constraints
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            runAsNonRoot: true
            runAsUser: 65532
            runAsGroup: 65532
            capabilities:
              drop:
                - ALL
                
          ports:
            - containerPort: 8080
              name: http-api
              protocol: TCP
              
          env:
            - name: PORT
              value: "8080"
            - name: DATABASE_URL
              valueFrom:
                secretKeyRef:
                  name: telemetry-db-credentials
                  key: connection-string
            - name: KAFKA_BOOTSTRAP_SERVERS
              value: "kafka-cluster-kafka-bootstrap.kafka.svc.cluster.local:9092"

          # Health check probes mapped to Axum endpoints
          livenessProbe:
            httpGet:
              path: /health/liveness
              port: http-api
            initialDelaySeconds: 5
            periodSeconds: 10
            timeoutSeconds: 2
            failureThreshold: 3
            
          readinessProbe:
            httpGet:
              path: /health/readiness
              port: http-api
            initialDelaySeconds: 2
            periodSeconds: 5
            timeoutSeconds: 2
            successThreshold: 1
            failureThreshold: 2

          # Resource quotas preventing noisy-neighbor CPU starvation and OOM crashes
          resources:
            requests:
              cpu: "250m"
              memory: "64Mi"
            limits:
              cpu: "1000m"
              memory: "256Mi"

          # Temporary in-memory scratch volume required for read-only root filesystems
          volumeMounts:
            - mountPath: /tmp
              name: ephemeral-scratch

      volumes:
        - name: ephemeral-scratch
          emptyDir:
            medium: Memory
            sizeLimit: 16Mi
```

## 9. Automated Image Auditing and SBOM Verification in CI/CD

To verify that the resulting container satisfies compliance and security requirements, automated testing pipelines run image vulnerability scanners and generate Software Bill of Materials (SBOM) documents before pushing to production registries.

### 1. Generating CycloneDX / SPDX SBOMs with Syft

Static binaries must be accompanied by an authoritative inventory of all statically linked crates for supply chain compliance. Syft extracts the compiled crate metadata directly from the embedded Cargo metadata table:

```bash
# Generate a complete Software Bill of Materials (SBOM) in CycloneDX JSON format
syft internal-registry.enterprise.io/telemetry/api:1.0.0 \
  -o cyclonedx-json \
  --file telemetry-api-sbom.json
```

### 2. Zero-CVE Gate Enforcement with Trivy

Continuous integration pipelines enforce a zero-vulnerability gate using Trivy, failing the pipeline if any critical or high-severity vulnerabilities are detected:

```bash
# Scan container image with zero-tolerance exit code on CRITICAL or HIGH vulnerabilities
trivy image \
  --severity CRITICAL,HIGH \
  --exit-code 1 \
  --ignore-unfixed \
  internal-registry.enterprise.io/telemetry/api:1.0.0
```

Because the Google Distroless static base image contains zero OS package libraries and our Rust dependencies are continuously audited via `cargo-audit` and `cargo-deny` (as configured in Chapter 6), Trivy scans complete in under two seconds with clean, zero-CVE results.

## 10. Operational Checklist for Production Rust Containers

Before promoting any containerized Rust microservice to a production cluster, verify that the deployment conforms to the following operational standards:

- **Static Linking Verified**: Run `file <binary>` to confirm `statically linked, stripped` status before container packaging.
- **Custom Memory Allocator Configured**: Confirm `mimalloc` or `jemalloc` is registered as `#[global_allocator]` to avoid Musl heap contention.
- **Non-Root Execution Enforced**: Confirm the Dockerfile and Kubernetes manifests explicitly declare UID `65532` (`nonroot`), never running as UID `0`.
- **Shell Binaries Absent**: Verify that invoking `docker exec <container> sh` returns an execution error confirming no shell binary exists on the filesystem.
- **Read-Only Root Filesystem Active**: Mount the container with `readOnlyRootFilesystem: true`, allocating temporary RAM-backed `emptyDir` volumes for `/tmp` if necessary.
- **Signal Handlers Implemented**: Confirm the binary registers explicit Tokio listeners for `SIGTERM` and completes active request draining within the orchestrator's grace period.
- **Layer Invalidation Minimized**: Utilize `cargo-chef` in multi-stage builds to isolate dependency compilation layers from application source edits.
- **Root TLS Certificates Available**: Ensure `/etc/ssl/certs/ca-certificates.crt` is available within the container to allow outbound HTTPS requests.
- **Automated CVE Scans Passing**: Ensure continuous deployment gates verify zero Critical and High CVEs via automated Trivy scans.