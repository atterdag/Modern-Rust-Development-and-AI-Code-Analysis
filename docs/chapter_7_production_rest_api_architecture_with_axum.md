---
title: "Chapter 7: Production REST API Architecture with Axum"
aliases:
  - "Chapter 7"
description: "Builds a production HTTP service with Axum using hexagonal (ports and adapters) architecture: extractors, shared state, Tower middleware, typed error responses, tracing and socket-free integration tests."
type: "chapter"
chapter: 7
part: 3
part_title: "Enterprise Backend Services, Persistence & Event Streaming"
primary_domain: "REST Microservices"
reading_order: 9
previous: "[[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]]"
next: "[[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]]"
prerequisites:
  - "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
  - "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
recommended_prerequisites:
  - "[[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]]"
assumed_knowledge:
  - "HTTP and REST fundamentals"
  - "JSON request and response handling"
learning_objectives:
  - "Separate transport routing from domain logic with ports and adapters"
  - "Use Axum extractors and respect single-consumption body rules"
  - "Inject dependencies through State(Arc<AppState>)"
  - "Compose Tower middleware for tracing, timeouts and CORS"
  - "Map typed errors to HTTP responses and test without opening sockets"
key_concepts:
  - "[[anyhow]]"
  - "[[Associated Types]]"
  - "[[Dynamically Sized Types and Fat Pointers]]"
  - "[[Extractor Pattern]]"
  - "[[Future Trait]]"
  - "[[Hexagonal Architecture]]"
  - "[[Interior Mutability]]"
  - "[[Newtype Pattern]]"
  - "[[OpenTelemetry]]"
  - "[[Question Mark Operator]]"
  - "[[Smart Pointers]]"
  - "[[thiserror]]"
  - "[[Tokio Runtime]]"
  - "[[Tower Service and Layer]]"
  - "[[Trait Bounds]]"
  - "[[Trait Objects]]"
  - "[[Traits]]"
technologies:
  - "axum"
  - "tokio"
  - "tower"
  - "tower-http"
  - "tracing"
  - "OpenTelemetry"
deliverable: "The telemetry-api REST microservice with health probes, ingestion endpoints and socket-free integration tests using tower::ServiceExt::oneshot."
artifacts:
  - "telemetry-api"
milestone_gate: "Gate 3: Data & Services Mastery (after Chapter 10)"
learning_tracks:
  - "Track A: Full Systems Architecture"
  - "Track B: Backend Infrastructure & Data Engineering"
external_resources:
  - "Zero to Production in Rust (Luca Palmieri)"
tags:
  - "chapter"
  - "part-3"
---

# Chapter 7: Production REST API Architecture with Axum

Modern backend engineering demands web services that combine predictable sub-millisecond latencies, fearless concurrency, and uncompromising memory safety. When engineering microservices in Rust, developers transition away from traditional interpreted MVC frameworks—such as Python's FastAPI or Flask—toward lightweight, composable systems built on asynchronous foundational runtimes. In this architectural tier, the Axum web framework serves as the standard for high-throughput HTTP transport. By pairing Axum with Tokio, Tower, and Tracing, engineers construct modular, hexagonal backends that strictly decouple network serialization from business domain invariants while enforcing contract validation entirely at compile time.

## 1. Architectural Foundations: Clean and Hexagonal Architecture in Rust Services

Web frameworks in scripting ecosystems often encourage tight coupling between HTTP route definitions, ORM data models, and business logic. In production Rust services, this pattern creates fragility: borrowing rules, thread safety constraints (`Send + Sync`), and type-state transitions require deliberate boundaries. Hexagonal architecture (also known as Ports and Adapters) provides the structural model required to isolate core domain logic from transport protocols and persistence mechanisms.

The architecture organizes the system into distinct concentric layers:

- **Domain Layer (Core)**: Pure business models, state transitions, and core invariants without any knowledge of HTTP concepts such as headers, query parameters, status codes, or JSON formatting.
- **Application Layer (Use Cases)**: Orchestrates domain entities and coordinates workflows across inbound ports (service interfaces).
- **Infrastructure Layer (Adapters)**: Implements outbound ports, such as database repositories, Kafka producers, or external HTTP clients.
- **Entry Layer (Transport Adapter)**: Exposes public HTTP endpoints using Axum handlers, deserializing raw HTTP payloads into validated Data Transfer Objects (DTOs), mapping them to domain types, invoking application services, and translating domain outcomes into standardized HTTP responses.

This structural separation ensures that changes in HTTP specifications, serialization libraries, or routing libraries never bleed into domain rules.

## 2. The Axum Web Framework and the Extractor Pattern

Axum is designed as a modular routing and extraction facade built directly on top of `tokio` (the async runtime), `hyper` (the low-level HTTP engine), and `tower` (the service abstraction library). Unlike traditional monolithic frameworks, Axum does not rely on reflection, global registries, or complex middleware macros. Instead, request handling is driven by the **Extractor Pattern**.

### Anatomy of an Axum Handler

In Axum, a handler is any asynchronous function whose arguments implement the `FromRequest` or `FromRequestParts` traits, and whose return type implements `IntoResponse`:

```rust
pub async fn ingest_telemetry_handler(
    State(state): State<Arc<AppState>>,
    HeaderMap(headers): HeaderMap,
    Json(payload): Json<IngestTelemetryRequest>,
) -> Result<impl IntoResponse, AppError> {
    // Handler logic executing against validated data
}
```

Axum leverages Rust’s type system to resolve request dependencies declaratively. When a request arrives, Axum inspects the function signature and executes each extractor in sequence before invoking the function body. If any extractor fails (for instance, if an incoming JSON payload does not match the target schema), execution short-circuits immediately and returns a formatted rejection error without executing the handler logic.

### Essential Type-Safe Extractors

Axum provides a comprehensive set of built-in extractors that eliminate boilerplate parsing code:

|   |   |   |   |
|---|---|---|---|
|Extractor|Source Location|Underlying Trait|Primary Use Case|
|`Path<T>`|URI Path Segments|`FromRequestParts`|Extracting typed URL variables (e.g., `/api/v1/nodes/:id`).|
|`Query<T>`|URL Query Parameters|`FromRequestParts`|Deserializing pagination, filters, and search parameters.|
|`HeaderMap` / `TypedHeader<T>`|HTTP Request Headers|`FromRequestParts`|Inspecting correlation IDs, authentication tokens, or content types.|
|`State<T>`|Application Context|`FromRequestParts`|Injecting shared, thread-safe application state and service handles.|
|`Json<T>`|HTTP Request Body|`FromRequest`|Buffering and deserializing JSON payloads using `serde`.|

### Critical Rule: Ordering of Extractors and Body Consumption

Extractors in Axum fall into two distinct mechanical categories:

1. `**FromRequestParts**`: Extractors that inspect only request metadata (such as URI path segments, query strings, headers, and extensions). These extractors do not consume the streaming request body and can appear in any order.
2. `**FromRequest**`: Extractors that consume the underlying HTTP streaming body (such as `Json<T>`, `String`, or `Bytes`).

Because an HTTP request body is an asynchronous stream that can only be read once from the TCP socket, **any extractor that consumes the body must be placed as the final argument in the handler's parameter list**.

```rust
// CORRECT: Metadata extractors precede the body-consuming Json extractor
async fn valid_handler(
    Path(id): Path<Uuid>,
    Query(filter): Query<FilterParams>,
    State(state): State<Arc<AppState>>,
    Json(payload): Json<TelemetryUpdate>, // Final argument
) -> impl IntoResponse {
    // ...
}

// COMPILE ERROR: Json consumes the body before State can run
async fn invalid_handler(
    Json(payload): Json<TelemetryUpdate>, // Consumes streaming body
    State(state): State<Arc<AppState>>,   // Compiler rejection: type does not implement Handler
) -> impl IntoResponse {
    // ...
}
```

Violating this ordering causes `rustc` to emit a type mismatch error stating that the handler function does not satisfy the `Handler` trait. Understanding this compile-time invariant prevents frustrating debugging cycles during route registration.

## 3. State Management and Dependency Injection via `State`

Production microservices require access to shared resources, including database connection pools, cache clients, configuration settings, and background channel senders. Because Tokio distributes request tasks across a multi-threaded work-stealing thread pool, all shared state must be safe to pass and share across thread boundaries (`Send + Sync + 'static`).

### Thread-Safe State Sharing with `Arc<AppState>`

Axum provides the `State` extractor to pass application context into route handlers cleanly. State is made available to routes via the `.with_state()` router builder method:

```rust
use std::sync::Arc;
use tokio::sync::RwLock;
use std::collections::HashMap;

/// Shared application context holding operational dependencies
pub struct AppState {
    pub node_registry: RwLock<HashMap<String, (i64, usize)>>,
    pub service_name: String,
}

impl AppState {
    pub fn new(service_name: impl Into<String>) -> Self {
        Self {
            node_registry: RwLock::new(HashMap::new()),
            service_name: service_name.into(),
        }
    }
}
```

When registering routes in the router, the application state is wrapped in an atomic reference counter (`Arc`) to enable lightweight cloning across Tokio worker threads:

```rust
let shared_state = Arc::new(AppState::new("telemetry-ingress-v1"));

let app = Router::new()
    .route("/api/v1/telemetry", post(ingest_telemetry_handler))
    .route("/api/v1/health", get(health_check))
    .with_state(shared_state);
```

### Decoupling Dependencies via Service Traits

While directly accessing concrete state structs works for simple services, production enterprise architectures decouple business services using traits. This enables in-memory mock injection during integration testing without requiring live databases or network listeners.

```rust
use async_trait::async_trait;

#[async_trait]
pub trait TelemetryRepository: Send + Sync {
    async fn record_event(&self, event: &TelemetryEvent) -> Result<(), RepositoryError>;
    async fn fetch_latest(&self, node_id: &str) -> Result<Option<TelemetryEvent>, RepositoryError>;
}

pub struct DynAppState {
    pub repository: Arc<dyn TelemetryRepository>,
}
```

By storing trait objects (`Arc<dyn TelemetryRepository>`) or leveraging generic parameters within the state container, handlers interact strictly with defined service interfaces, preserving the hexagonal boundary.

## 4. Tower Middleware Pipelines and Resiliency Layers

Axum routes are built directly upon Tower's `Service` and `Layer` abstractions. Tower defines a uniform protocol for asynchronous request-response processing, allowing developers to compose reusable cross-cutting concerns—such as tracing, request timeouts, rate limiting, and CORS—into a cohesive pipeline using `tower::ServiceBuilder`.

### Composing Middleware with `ServiceBuilder`

Middleware layers wrap the router, executing in top-to-bottom order for incoming requests, and in reverse order for outgoing responses.

```rust
use std::time::Duration;
use tower::ServiceBuilder;
use tower_http::trace::TraceLayer;
use tower_http::timeout::TimeoutLayer;
use tower_http::cors::{CorsLayer, Any};

let middleware_stack = ServiceBuilder::new()
    // 1. Trace every request with structured spans
    .layer(TraceLayer::new_for_http())
    // 2. Enforce strict SLA: terminate requests taking longer than 5 seconds
    .layer(TimeoutLayer::new(Duration::from_secs(5)))
    // 3. Configure Cross-Origin Resource Sharing
    .layer(
        CorsLayer::new()
            .allow_origin(Any)
            .allow_methods(Any)
            .allow_headers(Any),
    );

let app = Router::new()
    .route("/api/v1/telemetry", post(ingest_telemetry_handler))
    .layer(middleware_stack)
    .with_state(shared_state);
```

### Critical Middleware Ordering Invariants

The sequence in which middleware layers are registered is architecturally significant:

- **Tracing Before Timeout**: Placing `TraceLayer` outside `TimeoutLayer` guarantees that if a request times out, the event is still captured within the tracing span, recording the resulting `408 Request Timeout` or `504 Gateway Timeout` status code.
- **Authentication Before Rate Limiting**: Placing an authentication extractor or middleware before a rate limiter allows the system to rate-limit by authenticated `UserId` or `TenantId` rather than falling back to coarse IP-based tracking.

## 5. Production Error Ergonomics: `IntoResponse` and Problem Details

In scripting frameworks, unhandled exceptions trigger global exception filters that often dump unstructured stack traces or generic 500 errors. In Rust, all errors are explicit values returned via `Result<T, E>`. In Axum, any error type returned from a handler must implement the `IntoResponse` trait to define how domain failures are transformed into HTTP responses.

### The Two-Tier Error Model: Domain vs. HTTP Transport

To avoid polluting the domain layer with HTTP status codes, production systems adopt a two-tier error hierarchy:

1. **Domain/Service Errors**: Defined using `thiserror` to model typed business logic failures (e.g., `NodeNotFound`, `DuplicateRegistration`, `InvalidPayload`).
2. **HTTP API Error Adapter**: A dedicated application-level error enum that wraps internal failures, logs security-sensitive details internally, and formats clean, standardized JSON payloads for clients.

```rust
use axum::response::{IntoResponse, Response};
use axum::http::StatusCode;
use axum::Json;
use serde::Serialize;
use thiserror::Error;

/// Strongly typed domain error variants
#[derive(Debug, Error)]
pub enum TelemetryError {
    #[error("Node with identifier '{0}' is not registered")]
    NodeNotFound(String),

    #[error("Telemetry timestamp is in the future: {0}")]
    InvalidTimestamp(i64),

    #[error("Underlying storage failure: {0}")]
    Storage(#[from] std::io::Error),
}

/// Standardized JSON error response body (RFC 7807 Problem Details style)
#[derive(Debug, Serialize)]
pub struct ErrorResponse {
    pub error_code: String,
    pub message: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub details: Option<String>,
}

/// HTTP Transport Error Wrapper
pub struct AppError(pub TelemetryError);

impl From<TelemetryError> for AppError {
    fn from(err: TelemetryError) -> Self {
        Self(err)
    }
}

impl IntoResponse for AppError {
    fn into_response(self) -> Response {
        let (status, code, message) = match &self.0 {
            TelemetryError::NodeNotFound(node_id) => (
                StatusCode::NOT_FOUND,
                "NODE_NOT_FOUND",
                format!("Node '{node_id}' does not exist in active registry"),
            ),
            TelemetryError::InvalidTimestamp(_) => (
                StatusCode::UNPROCESSABLE_ENTITY,
                "INVALID_TIMESTAMP",
                self.0.to_string(),
            ),
            TelemetryError::Storage(ref io_err) => {
                // Internal errors are logged with tracing, never exposed verbatim to clients
                tracing::error!(error = %io_err, "Internal database/IO persistence failure");
                (
                    StatusCode::INTERNAL_SERVER_ERROR,
                    "INTERNAL_SERVER_ERROR",
                    "An unexpected error occurred while processing the request".to_string(),
                )
            }
        };

        let body = Json(ErrorResponse {
            error_code: code.to_string(),
            message,
            details: None,
        });

        (status, body).into_response()
    }
}
```

This pattern guarantees that internal operational details (such as database connection strings or I/O failure paths) are safely captured in internal logs while public API consumers receive clean, actionable, and secure error contracts.

## 6. Distributed Observability: Structured Tracing and OpenTelemetry Integration

In distributed microservice environments, standard text logging using `println!` or basic log lines is insufficient. Systems require structured, context-aware telemetry that correlates logs, metrics, and distributed request traces across service boundaries.

Rust’s `tracing` ecosystem provides an instrumentation framework where execution flows are organized into **spans** (timed units of execution) containing structured key-value attributes.

### Instrumenting Async Route Handlers

The `#[tracing::instrument]` attribute macro automatically generates a span for an asynchronous function, capturing its arguments and recording execution duration:

```rust
use tracing::{info, warn, instrument};

#[instrument(
    name = "ingest_telemetry_event",
    skip(state, payload),
    fields(
        node_id = %payload.node_id,
        metric_count = payload.metrics.len()
    )
)]
pub async fn ingest_telemetry_handler(
    State(state): State<AppState>,
    Json(payload): Json<IngestTelemetryRequest>,
) -> Result<impl IntoResponse, AppError> {
    info!("Processing incoming telemetry batch");

    if payload.metrics.is_empty() {
        warn!("Received empty metric array from node");
        return Err(TelemetryError::InvalidTimestamp(0).into());
    }

    // Business workflow execution
    info!("Telemetry batch committed successfully");
    Ok((StatusCode::ACCEPTED, Json(IngestResponse {
        status: "ACCEPTED".to_string(),
        records_processed: payload.metrics.len(),
    })))
}
```

### Initializing the Tracing Subscriber

During application startup, a global `tracing_subscriber` must be initialized to collect spans and format them as structured JSON lines for container log aggregation systems (such as Fluentd, Datadog, or Grafana Loki):

```rust
use tracing_subscriber::{layer::SubscriberExt, util::SubscriberInitExt, EnvFilter};

pub fn init_observability() {
    tracing_subscriber::registry()
        .with(
            EnvFilter::try_from_default_env()
                .unwrap_or_else(|_| "telemetry_service=debug,tower_http=debug,axum=trace".into()),
        )
        .with(tracing_subscriber::fmt::layer().json())
        .init();
}
```

## 7. Comprehensive Code Example: The Telemetry REST Ingestion Service

Below is the complete, production-ready implementation of the `telemetry-service` API binary, bringing together Clean Architecture, Axum extractors, Tower middleware, structured error propagation, and tracing.

```rust
//! crates/entry/api/src/main.rs
//! Production REST API service for Telemetry Ingestion using Axum and Tokio.

use axum::{
    extract::{Path, State},
    http::StatusCode,
    response::{IntoResponse, Response},
    routing::{get, post},
    Json, Router,
};
use serde::{Deserialize, Serialize};
use std::{
    collections::HashMap,
    net::SocketAddr,
    sync::Arc,
    time::Duration,
};
use thiserror::Error;
use tokio::sync::RwLock;
use tower::ServiceBuilder;
use tower_http::{
    cors::{Any, CorsLayer},
    timeout::TimeoutLayer,
    trace::TraceLayer,
};
use tracing::{info, instrument, warn};
use tracing_subscriber::{layer::SubscriberExt, util::SubscriberInitExt, EnvFilter};

// =============================================================================
// 1. DOMAIN & DTO DEFINITIONS
// =============================================================================

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MetricPoint {
    pub name: String,
    pub value: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct IngestTelemetryRequest {
    pub node_id: String,
    pub timestamp: i64,
    pub metrics: Vec<MetricPoint>,
}

#[derive(Debug, Serialize)]
pub struct IngestResponse {
    pub status: String,
    pub records_processed: usize,
}

#[derive(Debug, Clone, Serialize)]
pub struct NodeSummary {
    pub node_id: String,
    pub last_seen: i64,
    pub metric_count: usize,
}

// =============================================================================
// 2. DOMAIN & TRANSPORT ERROR HANDLING
// =============================================================================

#[derive(Debug, Error)]
pub enum ServiceError {
    #[error("Node '{0}' not found in registry")]
    NodeNotFound(String),

    #[error("Payload validation failed: {0}")]
    Validation(String),

    #[error("Internal service failure")]
    Internal,
}

#[derive(Debug, Serialize)]
pub struct ApiErrorPayload {
    pub code: String,
    pub message: String,
}

pub struct AppError(pub ServiceError);

impl From<ServiceError> for AppError {
    fn from(err: ServiceError) -> Self {
        Self(err)
    }
}

impl IntoResponse for AppError {
    fn into_response(self) -> Response {
        let (status, code, message) = match &self.0 {
            ServiceError::NodeNotFound(id) => (
                StatusCode::NOT_FOUND,
                "NOT_FOUND",
                format!("Node with ID '{id}' does not exist"),
            ),
            ServiceError::Validation(msg) => {
                (StatusCode::BAD_REQUEST, "VALIDATION_FAILED", msg.clone())
            }
            ServiceError::Internal => (
                StatusCode::INTERNAL_SERVER_ERROR,
                "INTERNAL_ERROR",
                "An unexpected internal error occurred".to_string(),
            ),
        };

        let payload = Json(ApiErrorPayload { code: code.to_string(), message });
        (status, payload).into_response()
    }
}

// =============================================================================
// 3. APPLICATION STATE
// =============================================================================

#[derive(Debug, Clone)]
pub struct AppState {
    pub registry: Arc<RwLock<HashMap<String, (i64, usize)>>>,
}

impl AppState {
    pub fn new() -> Self {
        Self {
            registry: Arc::new(RwLock::new(HashMap::new())),
        }
    }
}

// =============================================================================
// 4. ROUTE HANDLERS
// =============================================================================

#[instrument(skip(state))]
pub async fn health_check(State(_state): State<AppState>) -> impl IntoResponse {
    (StatusCode::OK, Json(serde_json::json!({ "status": "UP" })))
}

#[instrument(
    name = "telemetry_ingest",
    skip(state, payload),
    fields(node_id = %payload.node_id, batch_size = payload.metrics.len())
)]
pub async fn ingest_telemetry_handler(
    State(state): State<AppState>,
    Json(payload): Json<IngestTelemetryRequest>,
) -> Result<impl IntoResponse, AppError> {
    if payload.metrics.is_empty() {
        warn!("Rejected empty metrics batch");
        return Err(ServiceError::Validation("Metrics array cannot be empty".to_string()).into());
    }

    let mut lock = state.registry.write().await;
    lock.insert(payload.node_id.clone(), (payload.timestamp, payload.metrics.len()));

    info!(node_id = %payload.node_id, "Telemetry batch registered successfully");

    let response = IngestResponse {
        status: "ACCEPTED".to_string(),
        records_processed: payload.metrics.len(),
    };

    Ok((StatusCode::ACCEPTED, Json(response)))
}

#[instrument(skip(state))]
pub async fn get_node_summary_handler(
    State(state): State<AppState>,
    Path(node_id): Path<String>,
) -> Result<impl IntoResponse, AppError> {
    let lock = state.registry.read().await;
    
    match lock.get(&node_id) {
        Some(&(last_seen, metric_count)) => {
            let summary = NodeSummary {
                node_id,
                last_seen,
                metric_count,
            };
            Ok((StatusCode::OK, Json(summary)))
        }
        None => Err(ServiceError::NodeNotFound(node_id).into()),
    }
}

// =============================================================================
// 5. ROUTER CONSTRUCTION & APPLICATION BOOTSTRAP
// =============================================================================

pub fn create_router(state: AppState) -> Router {
    let middleware_stack = ServiceBuilder::new()
        .layer(TraceLayer::new_for_http())
        .layer(TimeoutLayer::new(Duration::from_secs(5)))
        .layer(
            CorsLayer::new()
                .allow_origin(Any)
                .allow_methods(Any)
                .allow_headers(Any),
        );

    Router::new()
        .route("/health", get(health_check))
        .route("/api/v1/telemetry", post(ingest_telemetry_handler))
        .route("/api/v1/nodes/:node_id", get(get_node_summary_handler))
        .layer(middleware_stack)
        .with_state(state)
}

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    tracing_subscriber::registry()
        .with(EnvFilter::try_from_default_env().unwrap_or_else(|_| "info,tower_http=debug".into()))
        .with(tracing_subscriber::fmt::layer())
        .init();

    let state = AppState::new();
    let app = create_router(state);

    let addr = SocketAddr::from(([0, 0, 0, 0], 8080));
    info!("Starting telemetry HTTP service listening on {}", addr);

    let listener = tokio::net::TcpListener::bind(addr).await?;
    axum::serve(listener, app).await?;

    Ok(())
}
```

## 8. End-to-End Testing and Verification Strategy

Testing web services often suffers from friction when tests require spinning up real TCP sockets or managing background daemon processes. Axum solves this cleanly through its Tower heritage: the `Router` implements Tower's `Service` trait, allowing developers to test HTTP interactions entirely in memory using `tower::ServiceExt::oneshot`.

### In-Memory Unit and Integration Testing

In-memory tests allocate no network sockets and execute asynchronously in microseconds, making them ideal for high-speed continuous integration suites:

```rust
#[cfg(test)]
mod tests {
    use super::*;
    use axum::{
        body::Body,
        http::{Request, StatusCode},
    };
    use http_body_util::BodyExt;
    use tower::ServiceExt; // Provides `oneshot()`

    #[tokio::test]
    async fn test_health_check_returns_ok() {
        let state = AppState::new();
        let app = create_router(state);

        let response = app
            .oneshot(
                Request::builder()
                    .uri("/health")
                    .body(Body::empty())
                    .unwrap(),
            )
            .await
            .expect("Failed to execute request");

        assert_eq!(response.status(), StatusCode::OK);
        
        let body = response.into_body().collect().await.unwrap().to_bytes();
        let json: serde_json::Value = serde_json::from_slice(&body).unwrap();
        assert_eq!(json["status"], "UP");
    }

    #[tokio::test]
    async fn test_ingest_telemetry_success_and_query() {
        let state = AppState::new();
        let app = create_router(state);

        let payload = IngestTelemetryRequest {
            node_id: "edge-gateway-01".to_string(),
            timestamp: 1773000000,
            metrics: vec![MetricPoint { name: "cpu_load".to_string(), value: 0.42 }],
        };

        // 1. Post telemetry event
        let ingest_req = Request::builder()
            .method("POST")
            .uri("/api/v1/telemetry")
            .header("Content-Type", "application/json")
            .body(Body::from(serde_json::to_vec(&payload).unwrap()))
            .unwrap();

        let ingest_res = app.clone().oneshot(ingest_req).await.unwrap();
        assert_eq!(ingest_res.status(), StatusCode::ACCEPTED);

        // 2. Query node status
        let query_req = Request::builder()
            .method("GET")
            .uri("/api/v1/nodes/edge-gateway-01")
            .body(Body::empty())
            .unwrap();

        let query_res = app.oneshot(query_req).await.unwrap();
        assert_eq!(query_res.status(), StatusCode::OK);

        let body = query_res.into_body().collect().await.unwrap().to_bytes();
        let summary: NodeSummary = serde_json::from_slice(&body).unwrap();
        assert_eq!(summary.node_id, "edge-gateway-01");
        assert_eq!(summary.metric_count, 1);
    }

    #[tokio::test]
    async fn test_ingest_telemetry_empty_metrics_returns_bad_request() {
        let state = AppState::new();
        let app = create_router(state);

        let payload = IngestTelemetryRequest {
            node_id: "edge-gateway-02".to_string(),
            timestamp: 1773000000,
            metrics: vec![], // Empty metrics vector
        };

        let req = Request::builder()
            .method("POST")
            .uri("/api/v1/telemetry")
            .header("Content-Type", "application/json")
            .body(Body::from(serde_json::to_vec(&payload).unwrap()))
            .unwrap();

        let res = app.oneshot(req).await.unwrap();
        assert_eq!(res.status(), StatusCode::BAD_REQUEST);

        let body = res.into_body().collect().await.unwrap().to_bytes();
        let err: ApiErrorPayload = serde_json::from_slice(&body).unwrap();
        assert_eq!(err.code, "VALIDATION_FAILED");
    }
}
```

## 9. Conclusion and Next Steps

By combining Axum, Tower, and Tokio under Clean Architecture, we have transformed our standalone command-line telemetry inspector into a high-concurrency, network-accessible ingestion service. The extractor pattern ensures that invalid payloads are rejected at the network perimeter, `State` delivers thread-safe dependency injection without global state, and Tower middleware provides operational resilience.

In **Chapter 8**, we expand our infrastructure layer from in-memory synchronization primitives to persistent relational storage, exploring **Relational Persistence with PostgreSQL and SQLx**, compile-time verified queries, connection pooling, and transactional data boundaries.