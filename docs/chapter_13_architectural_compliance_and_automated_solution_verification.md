---
title: "Chapter 13: Architectural Compliance and Automated Solution Verification"
subtitle: "Mapping Formal DMN Rules to Rust Codebases and Runtime Telemetry"
aliases:
  - "Chapter 13"
description: "Closes the loop between architecture rules and code: extracts workspace topology with syn, maps code metadata and runtime telemetry into FEEL contexts, and enforces DMN compliance rules as CI gates."
type: "chapter"
chapter: 13
part: 4
part_title: "Business Rule Engines & Formal Verification (DMN & FEEL)"
primary_domain: "Solution Verification"
reading_order: 15
previous: "[[chapter_12_executing_decision_model_and_notation_dmn_decision_tables|Chapter 12]]"
next: "[[chapter_14_modern_web_frontends_with_rust_and_webassembly|Chapter 14]]"
prerequisites:
  - "[[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]]"
  - "[[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]]"
  - "[[chapter_12_executing_decision_model_and_notation_dmn_decision_tables|Chapter 12]]"
recommended_prerequisites:
  - "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
assumed_knowledge:
  - "CI/CD pipeline concepts"
  - "Layered or hexagonal architecture principles"
learning_objectives:
  - "Extract crate dependencies and module topology from source with syn"
  - "Map static code metadata and runtime telemetry into FEEL contexts"
  - "Express architectural compliance rules as DMN decision tables"
  - "Enforce verification gates in CI with custom Cargo subcommands"
key_concepts:
  - "[[Abstract Syntax Tree]]"
  - "[[Cargo Workspace]]"
  - "[[DMN]]"
  - "[[FEEL]]"
  - "[[Hexagonal Architecture]]"
  - "[[Living Documentation]]"
technologies:
  - "syn"
  - "cargo subcommands"
  - "feel-engine"
  - "dmn-engine"
deliverable: "The arch-verifier utility, auditing module coupling, unsafe usage and error propagation rules during build pipelines."
artifacts:
  - "arch-verifier"
milestone_gate: "Gate 4: Enterprise Systems Mastery (after Chapter 17)"
learning_tracks:
  - "Track A: Full Systems Architecture"
  - "Track C: Formal Verification & Enterprise Governance"
external_resources: []
tags:
  - "chapter"
  - "part-4"
---

# Chapter 13: Architectural Compliance and Automated Solution Verification — Mapping Formal DMN Rules to Rust Codebases and Runtime Telemetry

In enterprise systems engineering, maintaining alignment between high-level architectural designs and the physical codebase is a persistent challenge. Architectural guidelines—such as strict hexagonal layering, dependency inversion boundaries, concurrency limits, and operational performance standards—are frequently documented in architectural specifications. Over successive development iterations, however, code drift can erode these boundaries. Developers may introduce direct dependencies between domain services and persistence layers, inadvertently call blocking operations inside asynchronous executors, or breach execution latency budgets under peak load. Traditional continuous integration pipelines rely on disconnected linters and manual pull request reviews, which lack formal semantic models and cannot cross-validate static source structure against dynamic execution behavior.

This chapter bridges the formal decision engines constructed in earlier chapters with the structural introspection capabilities of the Rust compiler. By leveraging the Friendly Enough Expression Language (FEEL) interpreter from Chapter 11 and the Decision Model and Notation (DMN) execution engine from Chapter 12, we construct an automated verification harness: `arch-verifier`. This engine treats both static Abstract Syntax Tree (AST) metadata and live telemetric stream events as structured FEEL contexts. It evaluates these contexts against authoritative DMN decision tables representing organizational governance controls. If a developer introduces code violating an architectural constraint—or if a deployed service breaches an operational policy—the verification engine detects the non-conformance, flags the precise line or event, and halts deployment within the continuous integration pipeline.

## 1. The Architecture-Code Invariance Problem

Software architecture is defined by boundaries, constraints, and invariants. In layered and hexagonal architectures, domain logic must remain decoupled from persistence and network infrastructure. Concurrency guidelines enforce that blocking operational calls must never execute within non-blocking asynchronous executor threads. Operational standards require services to adhere to strict latency and throughput envelopes.

When architectural policies exist solely as prose, automated verification is impossible. Linters such as Clippy enforce language-level idioms, but they lack awareness of macro-level organizational architecture. Static analysis frameworks developed for foreign runtimes rely on dynamic reflection or mutable bytecode inspection, neither of which exists in Rust's compiled, monomorphized execution model.

To establish automated verification, architectural policies must be codified as declarative, executable logic. Decision Model and Notation (DMN) provides an international, vendor-neutral standard for modeling technical and organizational decisions. By pairing DMN decision tables with the Friendly Enough Expression Language (FEEL), architects can express multi-dimensional rules incorporating set membership, interval ranges, regex patterns, and boolean logic.

|   |   |   |   |
|---|---|---|---|
|Verification Dimension|Traditional Approach|Defect Manifestation|DMN / FEEL Automated Enforcement|
|**Crate Dependency Direction**|Manual code review / README diagrams|Infrastructure crate directly imported into Domain crate|Static dependency matrix evaluated against DMN layer compatibility table|
|**Interface Boundaries**|Naming conventions (`*Repository`)|Handlers bypassing domain services to execute raw SQL|AST traversal mapping struct field types to allowed interface contracts|
|**Concurrency Invariants**|Developer vigilance during async coding|`std::thread::sleep` executed inside a Tokio task|Function call AST extraction checked against async barrier decision table|
|**Runtime Service SLAs**|Alert thresholds firing after production degradation|P99 latency exceeding 50ms during traffic bursts|Live Kafka telemetry events passed through DMN performance decision tables|

By modeling architectural constraints in DMN, the rules remain human-readable for enterprise architects while functioning as automated compile-time assertions for systems engineers.

## 2. Ingesting Source Code Topology into Structured FEEL Contexts

To evaluate a codebase against DMN decision tables, the verification engine must transform Rust source code into structured data compatible with the FEEL evaluation context developed in Chapter 11.

Rust source files are parsed into an Abstract Syntax Tree (AST) using the `syn` crate. We construct an extractor that visits every crate, module, struct, function, and import statement across the Cargo workspace. The extractor projects these syntax elements into a strongly typed `CodeTopology` structure, which converts directly into a nested `FeelValue::Context` (a key-value map of FEEL values).

### Defining the Architectural AST Visitor

The extractor implements the `syn::visit::Visit` trait, scanning workspace crates for architectural declarations, dependency relationships, and macro attributes.

```rust
// crates/arch-verifier/src/extractor.rs

use std::collections::HashMap;
use std::path::{Path, PathBuf};
use syn::visit::{self, Visit};
use syn::{ItemFn, ItemStruct, ItemUse, UseTree};

#[derive(Debug, Clone, Default)]
pub struct ModuleMetrics {
    pub file_path: String,
    pub crate_name: String,
    pub module_path: String,
    pub is_async_context: bool,
    pub imports: Vec<String>,
    pub structs: Vec<StructMetadata>,
    pub function_calls: Vec<FunctionCallMetadata>,
}

#[derive(Debug, Clone)]
pub struct StructMetadata {
    pub name: String,
    pub visibility: String,
    pub derives: Vec<String>,
    pub fields: Vec<FieldMetadata>,
}

#[derive(Debug, Clone)]
pub struct FieldMetadata {
    pub name: String,
    pub type_name: String,
    pub attributes: Vec<String>,
}

#[derive(Debug, Clone)]
pub struct FunctionCallMetadata {
    pub caller_function: String,
    pub callee_path: String,
    pub is_inside_async: bool,
    pub line_number: usize,
}

pub struct ArchitecturalVisitor {
    current_crate: String,
    current_file: String,
    current_fn: Option<String>,
    current_is_async: bool,
    metrics: ModuleMetrics,
}

impl ArchitecturalVisitor {
    pub fn new(crate_name: &str, file_path: &Path) -> Self {
        Self {
            current_crate: crate_name.to_string(),
            current_file: file_path.to_string_lossy().to_string(),
            current_fn: None,
            current_is_async: false,
            metrics: ModuleMetrics {
                file_path: file_path.to_string_lossy().to_string(),
                crate_name: crate_name.to_string(),
                ..Default::default()
            },
        }
    }

    pub fn finish(self) -> ModuleMetrics {
        self.metrics
    }
}

impl<'ast> Visit<'ast> for ArchitecturalVisitor {
    fn visit_item_use(&mut self, item: &'ast ItemUse) {
        fn extract_paths(tree: &UseTree, prefix: String, results: &mut Vec<String>) {
            match tree {
                UseTree::Path(path) => {
                    let next_prefix = if prefix.is_empty() {
                        path.ident.to_string()
                    } else {
                        format!("{}::{}", prefix, path.ident)
                    };
                    extract_paths(&path.tree, next_prefix, results);
                }
                UseTree::Name(name) => {
                    results.push(format!("{}::{}", prefix, name.ident));
                }
                UseTree::Rename(rename) => {
                    results.push(format!("{}::{}", prefix, rename.ident));
                }
                UseTree::Glob(_) => {
                    results.push(format!("{}::*", prefix));
                }
                UseTree::Group(group) => {
                    for item in &group.items {
                        extract_paths(item, prefix.clone(), results);
                    }
                }
            }
        }

        let mut imports = Vec::new();
        extract_paths(&item.tree, String::new(), &mut imports);
        self.metrics.imports.extend(imports);
        visit::visit_item_use(self, item);
    }

    fn visit_item_struct(&mut self, item: &'ast ItemStruct) {
        let visibility = match &item.vis {
            syn::Visibility::Public(_) => "pub",
            syn::Visibility::Restricted(_) => "pub(restricted)",
            syn::Visibility::Inherited => "private",
        }.to_string();

        let mut derives = Vec::new();
        for attr in &item.attrs {
            if attr.path().is_ident("derive") {
                if let Ok(nested) = attr.parse_args_with(
                    syn::punctuated::Punctuated::<syn::Path, syn::Token![,]>::parse_terminated,
                ) {
                    for path in nested {
                        derives.push(path.segments.last().unwrap().ident.to_string());
                    }
                }
            }
        }

        let fields = item.fields.iter().map(|f| {
            let name = f.ident.as_ref().map(|i| i.to_string()).unwrap_or_else(|| "_unnamed".to_string());
            let type_name = quote::quote!(#f.ty).to_string().replace(" ", "");
            let attributes = f.attrs.iter().map(|a| quote::quote!(#a).to_string()).collect();
            FieldMetadata { name, type_name, attributes }
        }).collect();

        self.metrics.structs.push(StructMetadata {
            name: item.ident.to_string(),
            visibility,
            derives,
            fields,
        });

        visit::visit_item_struct(self, item);
    }

    fn visit_item_fn(&mut self, item: &'ast ItemFn) {
        let prev_fn = self.current_fn.take();
        let prev_async = self.current_is_async;

        self.current_fn = Some(item.sig.ident.to_string());
        self.current_is_async = item.sig.asyncness.is_some();

        visit::visit_item_fn(self, item);

        self.current_fn = prev_fn;
        self.current_is_async = prev_async;
    }

    fn visit_expr_call(&mut self, item: &'ast syn::ExprCall) {
        let callee_path = quote::quote!(#item.func).to_string().replace(" ", "");
        if let Some(caller) = &self.current_fn {
            self.metrics.function_calls.push(FunctionCallMetadata {
                caller_function: caller.clone(),
                callee_path,
                is_inside_async: self.current_is_async,
                line_number: 0,
            });
        }
        visit::visit_expr_call(self, item);
    }
}
```

### Transforming Code Metadata into FEEL Contexts

Once AST traversal completes, the metadata is serialized into a dynamic `FeelValue::Context`. This allows FEEL expressions to interrogate code structure using standard dot-notation and list-filtering semantics.

```rust
// crates/arch-verifier/src/context_bridge.rs

use feel_engine::ast::FeelValue;
use crate::extractor::ModuleMetrics;
use std::collections::BTreeMap;

pub fn module_to_feel_context(module: &ModuleMetrics) -> FeelValue {
    let mut ctx = BTreeMap::new();

    ctx.insert("crate_name".to_string(), FeelValue::String(module.crate_name.clone()));
    ctx.insert("file_path".to_string(), FeelValue::String(module.file_path.clone()));
    
    let imports = module.imports.iter()
        .map(|i| FeelValue::String(i.clone()))
        .collect();
    ctx.insert("imports".to_string(), FeelValue::List(imports));

    let structs = module.structs.iter().map(|s| {
        let mut s_map = BTreeMap::new();
        s_map.insert("name".to_string(), FeelValue::String(s.name.clone()));
        s_map.insert("visibility".to_string(), FeelValue::String(s.visibility.clone()));
        
        let derives = s.derives.iter().map(|d| FeelValue::String(d.clone())).collect();
        s_map.insert("derives".to_string(), FeelValue::List(derives));

        let fields = s.fields.iter().map(|f| {
            let mut f_map = BTreeMap::new();
            f_map.insert("name".to_string(), FeelValue::String(f.name.clone()));
            f_map.insert("type".to_string(), FeelValue::String(f.type_name.clone()));
            let attrs = f.attributes.iter().map(|a| FeelValue::String(a.clone())).collect();
            f_map.insert("attributes".to_string(), FeelValue::List(attrs));
            FeelValue::Context(f_map)
        }).collect();
        
        s_map.insert("fields".to_string(), FeelValue::List(fields));
        FeelValue::Context(s_map)
    }).collect();
    ctx.insert("structs".to_string(), FeelValue::List(structs));

    let calls = module.function_calls.iter().map(|c| {
        let mut c_map = BTreeMap::new();
        c_map.insert("caller".to_string(), FeelValue::String(c.caller_function.clone()));
        c_map.insert("callee".to_string(), FeelValue::String(c.callee_path.clone()));
        c_map.insert("is_async".to_string(), FeelValue::Boolean(c.is_inside_async));
        FeelValue::Context(c_map)
    }).collect();
    ctx.insert("calls".to_string(), FeelValue::List(calls));

    FeelValue::Context(ctx)
}
```

## 3. Authoring Architectural Control Policies in DMN

With source code transformed into FEEL contexts, architectural policies are specified using standardized DMN decision tables. Consider two architectural rules:

1. **Rule 1 (Hexagonal Boundary Enforcement)**: Modules in the `telemetry-domain` crate must never import infrastructure dependencies (`telemetry-infra`, `sqlx`, `mongodb`, or `rdkafka`).
2. **Rule 2 (Async Safety Guard)**: Asynchronous functions must never invoke synchronous, thread-blocking primitives (`std::thread::sleep` or `std::fs::read_to_string`).

### Declarative DMN Specification (`architecture-rules.dmn`)

Below is the declarative DMN table defining these compliance boundaries. It uses a `Collect` hit policy to aggregate all violations detected across a single module.

```xml
<definitions id="ArchitecturalGovernance" name="Architectural Compliance Rules">
  <decision id="evaluate_module_compliance" name="Evaluate Module Compliance">
    <decisionTable id="dt_module_compliance" hitPolicy="COLLECT">
      
      <!-- Input Clauses mapped to FeelContext fields -->
      <input id="input_crate" label="Crate Name">
        <inputExpression typeRef="string">
          <text>crate_name</text>
        </inputExpression>
      </input>
      
      <input id="input_import" label="Imported Path">
        <inputExpression typeRef="string">
          <text>import_path</text>
        </inputExpression>
      </input>

      <input id="input_call" label="Invoked Function">
        <inputExpression typeRef="string">
          <text>call_path</text>
        </inputExpression>
      </input>

      <input id="input_is_async" label="Async Context">
        <inputExpression typeRef="boolean">
          <text>is_async</text>
        </inputExpression>
      </input>

      <!-- Output Clauses -->
      <output id="output_status" label="Compliance Status" name="status" typeRef="string"/>
      <output id="output_rule_id" label="Rule Identifier" name="rule_id" typeRef="string"/>
      <output id="output_message" label="Violation Diagnostic" name="message" typeRef="string"/>

      <!-- Rule 101: Domain cannot import Infrastructure -->
      <rule id="rule_hexagonal_infra_leak">
        <inputEntry id="ie_101_1"><text>"telemetry-domain"</text></inputEntry>
        <inputEntry id="ie_101_2"><text>contains(?, "telemetry_infra") or contains(?, "sqlx") or contains(?, "mongodb")</text></inputEntry>
        <inputEntry id="ie_101_3"><text>-</text></inputEntry>
        <inputEntry id="ie_101_4"><text>-</text></inputEntry>
        <outputEntry id="oe_101_1"><text>"VIOLATION"</text></outputEntry>
        <outputEntry id="oe_101_2"><text>"ARCH-001"</text></outputEntry>
        <outputEntry id="oe_101_3"><text>"Hexagonal Boundary Breach: Domain crate cannot depend on Infrastructure or persistence adapters."</text></outputEntry>
      </rule>

      <!-- Rule 102: Blocking calls inside Async Context -->
      <rule id="rule_async_blocking_call">
        <inputEntry id="ie_102_1"><text>-</text></inputEntry>
        <inputEntry id="ie_102_2"><text>-</text></inputEntry>
        <inputEntry id="ie_102_3"><text>"std::thread::sleep" or "std::fs::read_to_string"</text></inputEntry>
        <inputEntry id="ie_102_4"><text>true</text></inputEntry>
        <outputEntry id="oe_102_1"><text>"VIOLATION"</text></outputEntry>
        <outputEntry id="oe_102_2"><text>"ASYNC-002"</text></outputEntry>
        <outputEntry id="oe_102_3"><text>"Reactor Thread Starvation: Blocking operation invoked within an asynchronous task."</text></outputEntry>
      </rule>

    </decisionTable>
  </decision>
</definitions>
```

## 4. The Static Verification Engine: Evaluating Code Topology

The static verification engine reads the DMN file, walks the workspace filesystem, parses each `.rs` file into a `ModuleMetrics` struct, and executes the decision table against the resulting FEEL context.

```rust
// crates/arch-verifier/src/static_engine.rs

use std::path::Path;
use std::fs;
use anyhow::{Context, Result};
use dmn_engine::parser::DmnParser;
use dmn_engine::evaluator::DmnEvaluator;
use feel_engine::ast::FeelValue;
use crate::extractor::ArchitecturalVisitor;

#[derive(Debug)]
pub struct ArchitecturalViolation {
    pub rule_id: String,
    pub file_path: String,
    pub message: String,
}

pub struct StaticVerificationEngine {
    evaluator: DmnEvaluator,
}

impl StaticVerificationEngine {
    pub fn new(dmn_path: &Path) -> Result<Self> {
        let xml_content = fs::read_to_string(dmn_path)
            .with_context(|| format!("Failed to read DMN rulebook at {:?}", dmn_path))?;
        let definitions = DmnParser::parse_definitions(&xml_content)?;
        let evaluator = DmnEvaluator::new(definitions);
        Ok(Self { evaluator })
    }

    pub fn verify_crate(&self, crate_name: &str, crate_root: &Path) -> Result<Vec<ArchitecturalViolation>> {
        let mut violations = Vec::new();

        for entry in walkdir::WalkDir::new(crate_root)
            .into_iter()
            .filter_map(|e| e.ok())
            .filter(|e| e.path().extension().map_or(false, |ext| ext == "rs"))
        {
            let path = entry.path();
            let source = fs::read_to_string(path)?;
            let syn_file = syn::parse_file(&source)?;

            let mut visitor = ArchitecturalVisitor::new(crate_name, path);
            syn::visit::visit_file(&mut visitor, &syn_file);
            let metrics = visitor.finish();

            // Evaluate imports against DMN rules
            for import in &metrics.imports {
                let mut eval_context = std::collections::BTreeMap::new();
                eval_context.insert("crate_name".to_string(), FeelValue::String(crate_name.to_string()));
                eval_context.insert("import_path".to_string(), FeelValue::String(import.clone()));
                eval_context.insert("call_path".to_string(), FeelValue::Null);
                eval_context.insert("is_async".to_string(), FeelValue::Boolean(false));

                let result = self.evaluator.evaluate_decision(
                    "evaluate_module_compliance",
                    &FeelValue::Context(eval_context),
                )?;

                Self::extract_violations(&result, &metrics.file_path, &mut violations);
            }

            // Evaluate function calls against DMN rules
            for call in &metrics.function_calls {
                let mut eval_context = std::collections::BTreeMap::new();
                eval_context.insert("crate_name".to_string(), FeelValue::String(crate_name.to_string()));
                eval_context.insert("import_path".to_string(), FeelValue::Null);
                eval_context.insert("call_path".to_string(), FeelValue::String(call.callee_path.clone()));
                eval_context.insert("is_async".to_string(), FeelValue::Boolean(call.is_inside_async));

                let result = self.evaluator.evaluate_decision(
                    "evaluate_module_compliance",
                    &FeelValue::Context(eval_context),
                )?;

                Self::extract_violations(&result, &metrics.file_path, &mut violations);
            }
        }

        Ok(violations)
    }

    fn extract_violations(
        result: &FeelValue,
        file_path: &str,
        violations: &mut Vec<ArchitecturalViolation>,
    ) {
        if let FeelValue::List(rows) = result {
            for row in rows {
                if let FeelValue::Context(map) = row {
                    if let (Some(FeelValue::String(status)), Some(FeelValue::String(rule_id)), Some(FeelValue::String(msg))) =
                        (map.get("status"), map.get("rule_id"), map.get("message"))
                    {
                        if status == "VIOLATION" {
                            violations.push(ArchitecturalViolation {
                                rule_id: rule_id.clone(),
                                file_path: file_path.to_string(),
                                message: msg.clone(),
                            });
                        }
                    }
                }
            }
        }
    }
}
```

## 5. Runtime Conformance Engine: Continuous Telemetry Invariant Verification

Static verification guarantees that code topology matches design boundaries. However, critical architectural invariants only emerge at runtime:

- Service latency SLA compliance under distributed load.
- Message queue lag thresholds and dead-letter queue limits.
- Rate limits and tenant-specific resource consumption envelopes.

We extend the `arch-verifier` architecture to consume telemetry streams produced by our Axum, PostgreSQL, and Kafka services (Chapters 7 through 10). Live telemetry events are converted into FEEL contexts and streamed through an asynchronous conformance evaluator.

### Implementing the Asynchronous Conformance Consumer

The runtime consumer intercepts Kafka telemetry events and executes them against a runtime DMN rulebook.

```rust
// crates/arch-verifier/src/runtime_engine.rs

use std::sync::Arc;
use tokio::sync::mpsc;
use rdkafka::consumer::{StreamConsumer, Consumer};
use rdkafka::Message;
use feel_engine::ast::FeelValue;
use dmn_engine::evaluator::DmnEvaluator;
use anyhow::Result;
use tracing::{warn, error, info};

pub struct RuntimeConformanceEngine {
    consumer: Arc<StreamConsumer>,
    evaluator: Arc<DmnEvaluator>,
}

impl RuntimeConformanceEngine {
    pub fn new(consumer: StreamConsumer, evaluator: DmnEvaluator) -> Self {
        Self {
            consumer: Arc::new(consumer),
            evaluator: Arc::new(evaluator),
        }
    }

    pub async fn run_verification_loop(&self, mut shutdown_rx: mpsc::Receiver<()>) -> Result<()> {
        info!("Starting runtime telemetric architectural conformance evaluator...");

        loop {
            tokio::select! {
                _ = shutdown_rx.recv() => {
                    info!("Shutdown signal received. Halting telemetric verifier.");
                    break;
                }
                msg_result = self.consumer.recv() => {
                    match msg_result {
                        Ok(msg) => {
                            if let Some(payload) = msg.payload() {
                                self.process_telemetry_event(payload)?;
                            }
                        }
                        Err(e) => warn!("Kafka telemetry consumer read error: {:?}", e),
                    }
                }
            }
        }
        Ok(())
    }

    fn process_telemetry_event(&self, payload: &[u8]) -> Result<()> {
        let json_val: serde_json::Value = serde_json::from_slice(payload)?;
        
        let mut context_map = std::collections::BTreeMap::new();
        if let Some(service) = json_val.get("service_name").and_then(|v| v.as_str()) {
            context_map.insert("service_name".to_string(), FeelValue::String(service.to_string()));
        }
        if let Some(latency) = json_val.get("duration_ms").and_then(|v| v.as_f64()) {
            context_map.insert("duration_ms".to_string(), FeelValue::Number(rust_decimal::Decimal::from_f64_retain(latency).unwrap()));
        }
        if let Some(endpoint) = json_val.get("endpoint").and_then(|v| v.as_str()) {
            context_map.insert("endpoint".to_string(), FeelValue::String(endpoint.to_string()));
        }

        let result = self.evaluator.evaluate_decision(
            "evaluate_sla_conformance",
            &FeelValue::Context(context_map),
        )?;

        if let FeelValue::List(violations) = result {
            for v in violations {
                if let FeelValue::Context(v_map) = v {
                    if let Some(FeelValue::String(msg)) = v_map.get("alert_message") {
                        error!(target: "arch::compliance::runtime", "RUNTIME SLA BREACH DETECTED: {}", msg);
                    }
                }
            }
        }

        Ok(())
    }
}
```

## 6. Build Pipeline Integration: Cargo Custom Subcommands and Compliance Auditing

To enforce architectural compliance across development teams, verification executes automatically within developer workflows and automated deployment gates.

We package the static verification engine into a custom Cargo subcommand: `cargo-arch`. When an engineer runs `cargo arch verify`, the binary compiles, scans the workspace AST, parses the authoritative DMN models, and returns an exit code of `0` on success or `1` on architectural non-conformance.

### Implementing the Subcommand CLI

```rust
// crates/cargo-arch/src/main.rs

use clap::{Parser, Subcommand};
use std::path::PathBuf;
use std::process::ExitCode;
use arch_verifier::static_engine::StaticVerificationEngine;
use console::style;

#[derive(Parser)]
#[command(name = "cargo")]
#[command(bin_name = "cargo")]
enum CargoCli {
    Arch(ArchArgs),
}

#[derive(clap::Args)]
#[command(author, version, about = "Formal DMN-driven architectural compliance linter")]
struct ArchArgs {
    #[command(subcommand)]
    command: Commands,
}

#[derive(Subcommand)]
enum Commands {
    Verify {
        #[arg(short, long, default_value = "architecture-rules.dmn")]
        rules: PathBuf,
        #[arg(short, long, default_value = ".")]
        workspace_path: PathBuf,
    },
}

fn main() -> ExitCode {
    let CargoCli::Arch(args) = CargoCli::parse();

    match args.command {
        Commands::Verify { rules, workspace_path } => {
            println!("{}", style("Running formal architectural compliance check...").bold().cyan());

            let engine = match StaticVerificationEngine::new(&rules) {
                Ok(e) => e,
                Err(e) => {
                    eprintln!("{}: Failed to load DMN rules: {:?}", style("FATAL").red().bold(), e);
                    return ExitCode::FAILURE;
                }
            };

            let crates = vec![
                ("telemetry-domain", workspace_path.join("crates/telemetry-domain")),
                ("telemetry-infra", workspace_path.join("crates/telemetry-infra")),
                ("telemetry-api", workspace_path.join("crates/telemetry-api")),
            ];

            let mut all_violations = Vec::new();

            for (crate_name, crate_path) in crates {
                if !crate_path.exists() {
                    continue;
                }
                match engine.verify_crate(crate_name, &crate_path) {
                    Ok(mut violations) => all_violations.append(&mut violations),
                    Err(e) => {
                        eprintln!("{}: Error scanning crate '{}': {:?}", style("ERROR").red(), crate_name, e);
                        return ExitCode::FAILURE;
                    }
                }
            }

            if all_violations.is_empty() {
                println!("{}", style("All architectural constraints satisfied. Clean build.").green().bold());
                ExitCode::SUCCESS
            } else {
                println!("\n{}", style(format!("FAILED: {} architectural violations identified:", all_violations.len())).red().bold());
                for (idx, v) in all_violations.iter().enumerate() {
                    println!(
                        "  {}. [{}] in {}\n     {}",
                        idx + 1,
                        style(&v.rule_id).yellow().bold(),
                        style(&v.file_path).underlined(),
                        style(&v.message).white()
                    );
                }
                ExitCode::FAILURE
            }
        }
    }
}
```

### Automated CI Pipeline Gating

Automated build pipelines incorporate `cargo arch verify` as a mandatory validation gate before running release compilation:

1. **Step 1: Check Workspace Formatting**: Run `cargo fmt --check` to ensure syntactical conformity.
2. **Step 2: Static Idiom Linting**: Run `cargo clippy --workspace --all-targets -- -D warnings` to enforce Rust idiom constraints.
3. **Step 3: Formal Architectural Verification**: Execute `./target/release/cargo-arch arch verify --rules ./governance/architecture-rules.dmn` to enforce DMN business and architectural boundaries.
4. **Step 4: Unit and Integration Testing**: Run `cargo test --workspace` across both mock and containerized infrastructure adapters.
5. **Step 5: Audit Evidence Archival**: Export the verification summary into structured audit documentation to certify compliance before deployment.

## 7. Verification Checklist and Failure Diagnosis

When the verification engine flags a violation, engineers must diagnose whether the defect stems from invalid application logic or an outdated architectural rulebook.

### Architectural Triage Guide

1. **Diagnosis for** `**ARCH-001**` **(Boundary Breach: Domain importing Infrastructure)**:
    - _Cause_: A developer attempted to read from PostgreSQL or MongoDB directly inside a domain business entity.
    - _Resolution_: Define an abstract repository trait inside the domain crate. Implement the trait within `telemetry-infra`. Inject the concrete implementation via dynamic or static dispatch inside `telemetry-api`.
2. **Diagnosis for** `**ASYNC-002**` **(Reactor Starvation: Blocking call inside Async)**:
    - _Cause_: A developer called `std::thread::sleep` or standard synchronous file operations inside an async endpoint handler.
    - _Resolution_: Replace synchronous sleep calls with `tokio::time::sleep`. Replace synchronous filesystem operations with `tokio::fs` or dispatch the blocking work to Tokio's dedicated thread pool via `tokio::task::spawn_blocking`.
3. **Diagnosis for** `**SLA-003**` **(P99 Tail Latency Breach)**:
    - _Cause_: Downstream persistence latency spikes or lock contention on shared `Arc<Mutex<T>>` states under high load.
    - _Resolution_: Inspect distributed OpenTelemetry spans. Replace standard `Mutex` with `RwLock` or partition state into independent lock-free actor channels.

## Conclusion and System Progression

By implementing `arch-verifier`, we have transformed abstract architectural governance from passive documentation into an active, compile-time and runtime truth engine. Formal DMN specifications written by system architects now automatically govern the physical Rust source code and validate streaming telemetry.

In **Chapter 14**, we will extend our architecture into the browser, leveraging **WebAssembly (WASM)** and **Leptos** to build reactive user interfaces that share these identical domain models and FEEL validation rules between the server and the client.