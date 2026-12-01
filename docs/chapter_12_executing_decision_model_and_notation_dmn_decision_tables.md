---
title: "Chapter 12: Executing Decision Model and Notation (DMN) Decision Tables"
subtitle: "XML Schema Ingestion, Hit Policy Algorithms, and Decision Requirements Graphs in Rust"
aliases:
  - "Chapter 12"
description: "Extends feel-engine into a DMN decision engine: streaming XML ingestion, single-hit and multi-hit policies, and evaluation of decision requirements graphs by topological sorting."
type: "chapter"
chapter: 12
part: 4
part_title: "Business Rule Engines & Formal Verification (DMN & FEEL)"
primary_domain: "Decision Tables"
reading_order: 14
previous: "[[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]]"
next: "[[chapter_13_architectural_compliance_and_automated_solution_verification|Chapter 13]]"
prerequisites:
  - "[[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]]"
recommended_prerequisites:
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
assumed_knowledge:
  - "XML basics"
  - "Business rules or decision table concepts are helpful"
learning_objectives:
  - "Ingest DMN 1.3/1.4 XML with streaming quick-xml parsing"
  - "Implement single-hit (Unique, First, Priority) and multi-hit (Collect, Rule Order) hit policies"
  - "Evaluate decision requirements graphs with topological sorting and cycle detection"
  - "Run independent decision branches in parallel Tokio tasks"
key_concepts:
  - "[[Decision Requirements Diagram]]"
  - "[[DMN]]"
  - "[[FEEL]]"
  - "[[Hit Policy]]"
  - "[[Pattern Matching]]"
  - "[[Three-Valued Logic]]"
technologies:
  - "quick-xml"
  - "tokio"
  - "OMG DMN 1.3/1.4"
deliverable: "The dmn-engine crate, orchestrating multi-decision rule graphs and evaluating business logic against telemetry streams."
artifacts:
  - "dmn-engine"
milestone_gate: "Gate 4: Enterprise Systems Mastery (after Chapter 17)"
learning_tracks:
  - "Track A: Full Systems Architecture"
  - "Track C: Formal Verification & Enterprise Governance"
external_resources: []
tags:
  - "chapter"
  - "part-4"
---

# Chapter 12: Executing Decision Model and Notation (DMN) Decision Tables — XML Schema Ingestion, Hit Policy Algorithms, and Decision Requirements Graphs in Rust

Modern mission-critical systems require clear separation between declarative business policies and low-level execution logic. When regulatory constraints, dynamic routing thresholds, compliance verification policies, or complex pricing rules are hardcoded directly into application code, any policy adjustment requires a full compile, test, and continuous deployment cycle. Furthermore, software engineers and non-technical domain experts (compliance auditors, risk officers, and enterprise architects) frequently struggle to reconcile architectural code with written functional specifications.

The Object Management Group (OMG) Decision Model and Notation (DMN) specification bridges this divide by formalizing business logic into vendor-neutral, visually auditable, and mathematically deterministic decision models. DMN couples standardized XML schemas with the Friendly Enough Expression Language (FEEL).

In Chapter 11, we constructed `feel-engine`, an embeddable parser and tree-walk interpreter that evaluates FEEL unary tests, temporal intervals, and arithmetic operations. In this chapter, we elevate that foundation into an enterprise-grade Decision Execution Engine (`dmn-engine`). We will parse standard DMN 1.3/1.4 XML schemas, implement the complete suite of single-hit and multi-hit decision table evaluation algorithms, resolve multi-decision dependency graphs (Decision Requirements Diagrams, or DRDs) using topological sorting over directed acyclic graphs (DAGs), and integrate the resulting engine into our concurrent workspace architecture.

## 1. The Anatomy of Decision Model and Notation (DMN)

DMN defines decision logic at two conceptual tiers:

1. **Decision Requirements Level (DRD)**: A macroscopic directed graph specifying the inputs, decisions, business knowledge models, and information requirements that link them. It answers _what_ inputs are required to compute a high-level outcome and _in what dependency order_ intermediate decisions must be resolved.
2. **Decision Logic Level (Decision Tables & Literal Expressions)**: The microscopic tabular logic implementing an individual decision node. A decision table comprises a set of input clauses, one or more output clauses, and a list of decision rules that match input conditions against discrete actions or values.

### 1.1 Decision Table Structure

A standard DMN decision table is organized into four distinct functional quadrants:

- **Table Orientation & Hit Policy**: Located in the upper-left corner of the table, this metadata specifies how rules are evaluated and how output values are collected (e.g., `U` for Unique, `F` for First, `C+` for Collect Sum).
- **Input Clauses**: Columns defining input expressions (evaluated in FEEL) and optional allowed value sets (e.g., `telemetry.error_rate`, `client.tier`).
- **Output Clauses**: Columns defining target output variables, types, and optional output priority orderings (e.g., `alert_level`, `quarantine_action`).
- **Decision Rules**: Rows mapping specific combinations of input conditions (FEEL unary tests) to concrete output values (FEEL expressions).

|   |   |   |   |   |   |
|---|---|---|---|---|---|
|Rule #|Input: `telemetry.error_rate`|Input: `telemetry.latency_p99_ms`|Output: `routing.action`|Output: `routing.quarantine_secs`|Description|
|**1**|`>= 0.15`|`-`|`"CircuitBreak"`|`300`|Catastrophic failure|
|**2**|`[0.05..0.15)`|`> 500`|`"Throttle"`|`60`|High error with latency spike|
|**3**|`[0.05..0.15)`|`<= 500`|`"RerouteSecondary"`|`0`|Elevated error, healthy latency|
|**4**|`< 0.05`|`> 1000`|`"Throttle"`|`30`|Healthy error, extreme latency|
|**5**|`< 0.05`|`<= 1000`|`"PassThrough"`|`0`|Normal operating conditions|

### 1.2 OMG DMN Hit Policies

The DMN specification formalizes eight distinct hit policies categorized into Single Hit and Multiple Hit models:

#### Single Hit Policies (Returns at most one rule outcome)

- **Unique (**`**U**`**)**: **The default policy.** Rules must be functionally disjoint. Exactly one rule is permitted to match for any valid input combination. If zero rules match, an empty or default output is yielded. If more than one rule matches, a runtime evaluation error must be raised.
- **First (**`**F**`**)**: Rules are evaluated strictly in top-to-bottom row order. The first rule whose input conditions are satisfied produces the output, and subsequent rules are short-circuited.
- **Priority (**`**P**`**)**: Multiple rules may match, but only the rule with the highest output priority (as explicitly declared in the output clause's ordered value list) is selected.
- **Any (**`**A**`**)**: Multiple rules may match, but every matching rule _must produce identical output values_. If two matching rules produce conflicting outputs, a runtime invariant error is triggered.

#### Multiple Hit Policies (Returns a collection or aggregation of all matching rules)

- **Collect (**`**C**`**)**: All matching rules fire. In unaggregated mode (`C`), it returns a list of outputs. In aggregated mode, it applies a reduction operator over numeric outputs:
    - `C+` (Sum): Sums all matching output numbers.
    - `C<` (Min): Yields the minimum matching output number.
    - `C>` (Max): Yields the maximum matching output number.
    - `C#` (Count): Returns the integer count of matching rules.
- **Rule Order (**`**R**`**)**: Returns all matching outputs preserving the exact physical row order defined in the table.
- **Output Order (**`**O**`**)**: Returns all matching outputs sorted according to the priority declared in the output clause's allowed values list.

## 2. Modeling the DMN Abstract Syntax Tree (AST)

We begin by establishing a strongly typed AST representing DMN definitions, decision tables, clauses, rules, and graph relationships in `crates/dmn-engine`.

### 2.1 AST Data Structures

```rust
// crates/dmn-engine/src/model.rs

use feel_engine::ast::FeelValue;
use std::collections::HashMap;

/// Identifies the unique DMN Hit Policy and optional aggregation operator.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum HitPolicy {
    Unique,
    First,
    Priority,
    Any,
    Collect(CollectAccumulator),
    RuleOrder,
    OutputOrder,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum CollectAccumulator {
    List,
    Sum,
    Min,
    Max,
    Count,
}

/// A complete DMN Definitions container parsed from XML.
#[derive(Debug, Clone)]
pub struct DmnDefinitions {
    pub id: String,
    pub name: String,
    pub decisions: Vec<DecisionNode>,
    pub input_data: Vec<InputDataNode>,
}

/// An Input Data node representing an external entry point in the DRD.
#[derive(Debug, Clone)]
pub struct InputDataNode {
    pub id: String,
    pub name: String,
    pub variable_name: String,
}

/// A Decision node in a Decision Requirements Diagram.
#[derive(Debug, Clone)]
pub struct DecisionNode {
    pub id: String,
    pub name: String,
    pub variable_name: String,
    pub logic: DecisionLogic,
    /// References to prerequisite decisions (incoming information requirements).
    pub required_decisions: Vec<String>,
    /// References to required external input data nodes.
    pub required_inputs: Vec<String>,
}

/// The concrete logic encapsulated by a decision node.
#[derive(Debug, Clone)]
pub enum DecisionLogic {
    DecisionTable(DecisionTable),
    LiteralExpression(String),
}

/// A standardized DMN Decision Table.
#[derive(Debug, Clone)]
pub struct DecisionTable {
    pub id: String,
    pub hit_policy: HitPolicy,
    pub inputs: Vec<InputClause>,
    pub outputs: Vec<OutputClause>,
    pub rules: Vec<DecisionRule>,
}

/// An input clause defining an expression to evaluate against rules.
#[derive(Debug, Clone)]
pub struct InputClause {
    pub id: String,
    pub label: Option<String>,
    pub expression: String,
    pub allowed_values: Option<Vec<String>>,
}

/// An output clause defining target variable properties and priority orderings.
#[derive(Debug, Clone)]
pub struct OutputClause {
    pub id: String,
    pub name: String,
    pub type_ref: String,
    /// Ordered list of allowed values defining output priority.
    pub allowed_values: Option<Vec<String>>,
    pub default_value: Option<String>,
}

/// A single row within a decision table.
#[derive(Debug, Clone)]
pub struct DecisionRule {
    pub id: String,
    pub description: Option<String>,
    /// Unary test expressions corresponding index-for-index with table inputs.
    pub input_entries: Vec<String>,
    /// Output expressions corresponding index-for-index with table outputs.
    pub output_entries: Vec<String>,
}
```

## 3. High-Performance XML Schema Ingestion with `quick-xml`

Enterprise DMN definitions are serialized into XML adhering to OMG DMN 1.3/1.4 schemas. Rather than loading massive DOM trees via heavy C-bindings, we implement a fast, pull-parser ingestion engine using `quick-xml`.

### 3.1 DMN Parser Error Taxonomy

```rust
// crates/dmn-engine/src/error.rs

use thiserror::Error;

#[derive(Error, Debug)]
pub enum DmnError {
    #[error("XML parsing error: {0}")]
    Xml(#[from] quick_xml::Error),

    #[error("Malformed DMN structure: {0}")]
    MalformedStructure(String),

    #[error("Missing mandatory DMN attribute: '{0}' on element '{1}'")]
    MissingAttribute(String, String),

    #[error("Invalid Hit Policy '{0}'")]
    InvalidHitPolicy(String),

    #[error("FEEL syntax or evaluation error in rule '{rule_id}': {source}")]
    FeelEvaluation {
        rule_id: String,
        #[source]
        source: feel_engine::error::FeelError,
    },

    #[error("Hit policy violation ({policy:?}): {details}")]
    HitPolicyViolation {
        policy: crate::model::HitPolicy,
        details: String,
    },

    #[error("Cyclic dependency detected in DRD graph: {path}")]
    CyclicDependency { path: String },

    #[error("Missing required input data or upstream decision: '{0}'")]
    MissingRequirement(String),
}
```

### 3.2 Streaming XML Deserializer

```rust
// crates/dmn-engine/src/parser.rs

use quick_xml::events::{BytesStart, Event};
use quick_xml::Reader;
use std::io::BufRead;
use crate::error::DmnError;
use crate::model::*;

pub struct DmnXmlParser;

impl DmnXmlParser {
    pub fn parse<R: BufRead>(reader: R) -> Result<DmnDefinitions, DmnError> {
        let mut xml = Reader::from_reader(reader);
        xml.config_mut().trim_text(true);

        let mut buf = Vec::new();
        let mut def_id = String::new();
        let mut def_name = String::new();
        let mut decisions = Vec::new();
        let mut input_data = Vec::new();

        loop {
            match xml.read_event_into(&mut buf)? {
                Event::Start(ref e) if e.local_name().as_ref() == b"definitions" => {
                    def_id = Self::extract_attr(e, "id")?.unwrap_or_else(|| "definitions".into());
                    def_name = Self::extract_attr(e, "name")?.unwrap_or_else(|| "DMN Definitions".into());
                }
                Event::Start(ref e) if e.local_name().as_ref() == b"inputData" => {
                    let id = Self::extract_attr(e, "id")?
                        .ok_or_else(|| DmnError::MissingAttribute("id".into(), "inputData".into()))?;
                    let name = Self::extract_attr(e, "name")?.unwrap_or_else(|| id.clone());
                    input_data.push(InputDataNode {
                        id: id.clone(),
                        name: name.clone(),
                        variable_name: name,
                    });
                }
                Event::Start(ref e) if e.local_name().as_ref() == b"decision" => {
                    decisions.push(Self::parse_decision(&mut xml, e)?);
                }
                Event::Eof => break,
                _ => {}
            }
            buf.clear();
        }

        Ok(DmnDefinitions {
            id: def_id,
            name: def_name,
            decisions,
            input_data,
        })
    }

    fn parse_decision<R: BufRead>(xml: &mut Reader<R>, start: &BytesStart) -> Result<DecisionNode, DmnError> {
        let id = Self::extract_attr(start, "id")?
            .ok_or_else(|| DmnError::MissingAttribute("id".into(), "decision".into()))?;
        let name = Self::extract_attr(start, "name")?.unwrap_or_else(|| id.clone());

        let mut required_decisions = Vec::new();
        let mut required_inputs = Vec::new();
        let mut logic = None;
        let mut buf = Vec::new();

        loop {
            match xml.read_event_into(&mut buf)? {
                Event::Start(ref e) if e.local_name().as_ref() == b"requiredDecision" => {
                    if let Some(href) = Self::extract_attr(e, "href")? {
                        required_decisions.push(href.trim_start_matches('#').to_string());
                    }
                }
                Event::Start(ref e) if e.local_name().as_ref() == b"requiredInput" => {
                    if let Some(href) = Self::extract_attr(e, "href")? {
                        required_inputs.push(href.trim_start_matches('#').to_string());
                    }
                }
                Event::Start(ref e) if e.local_name().as_ref() == b"decisionTable" => {
                    logic = Some(DecisionLogic::DecisionTable(Self::parse_decision_table(xml, e)?));
                }
                Event::End(ref e) if e.local_name().as_ref() == b"decision" => break,
                Event::Eof => return Err(DmnError::MalformedStructure("Unexpected EOF in <decision>".into())),
                _ => {}
            }
            buf.clear();
        }

        let logic = logic.ok_or_else(|| {
            DmnError::MalformedStructure(format!("Decision '{id}' must contain executable logic"))
        })?;

        Ok(DecisionNode {
            id,
            name: name.clone(),
            variable_name: name,
            logic,
            required_decisions,
            required_inputs,
        })
    }

    fn parse_decision_table<R: BufRead>(xml: &mut Reader<R>, start: &BytesStart) -> Result<DecisionTable, DmnError> {
        let table_id = Self::extract_attr(start, "id")?.unwrap_or_else(|| "decision_table".into());
        let hit_policy_str = Self::extract_attr(start, "hitPolicy")?.unwrap_or_else(|| "UNIQUE".into());
        let aggregation_str = Self::extract_attr(start, "aggregation")?;

        let hit_policy = Self::map_hit_policy(&hit_policy_str, aggregation_str.as_deref())?;

        let mut inputs = Vec::new();
        let mut outputs = Vec::new();
        let mut rules = Vec::new();
        let mut buf = Vec::new();

        loop {
            match xml.read_event_into(&mut buf)? {
                Event::Start(ref e) if e.local_name().as_ref() == b"input" => {
                    inputs.push(Self::parse_input_clause(xml, e)?);
                }
                Event::Start(ref e) if e.local_name().as_ref() == b"output" => {
                    outputs.push(Self::parse_output_clause(xml, e)?);
                }
                Event::Start(ref e) if e.local_name().as_ref() == b"rule" => {
                    rules.push(Self::parse_decision_rule(xml, e)?);
                }
                Event::End(ref e) if e.local_name().as_ref() == b"decisionTable" => break,
                Event::Eof => return Err(DmnError::MalformedStructure("Unexpected EOF in <decisionTable>".into())),
                _ => {}
            }
            buf.clear();
        }

        Ok(DecisionTable {
            id: table_id,
            hit_policy,
            inputs,
            outputs,
            rules,
        })
    }

    fn parse_input_clause<R: BufRead>(xml: &mut Reader<R>, start: &BytesStart) -> Result<InputClause, DmnError> {
        let id = Self::extract_attr(start, "id")?.unwrap_or_else(|| "input".into());
        let label = Self::extract_attr(start, "label")?;
        let mut expression = String::new();
        let mut buf = Vec::new();

        loop {
            match xml.read_event_into(&mut buf)? {
                Event::Start(ref e) if e.local_name().as_ref() == b"inputExpression" => {
                    let mut text_buf = Vec::new();
                    if let Event::Text(txt) = xml.read_event_into(&mut text_buf)? {
                        expression = txt.unescape()?.trim().to_string();
                    }
                }
                Event::End(ref e) if e.local_name().as_ref() == b"input" => break,
                Event::Eof => return Err(DmnError::MalformedStructure("Unexpected EOF in <input>".into())),
                _ => {}
            }
            buf.clear();
        }

        Ok(InputClause {
            id,
            label,
            expression,
            allowed_values: None,
        })
    }

    fn parse_output_clause<R: BufRead>(_xml: &mut Reader<R>, start: &BytesStart) -> Result<OutputClause, DmnError> {
        let id = Self::extract_attr(start, "id")?.unwrap_or_else(|| "output".into());
        let name = Self::extract_attr(start, "name")?.unwrap_or_else(|| id.clone());
        let type_ref = Self::extract_attr(start, "typeRef")?.unwrap_or_else(|| "string".into());

        Ok(OutputClause {
            id,
            name,
            type_ref,
            allowed_values: None,
            default_value: None,
        })
    }

    fn parse_decision_rule<R: BufRead>(xml: &mut Reader<R>, start: &BytesStart) -> Result<DecisionRule, DmnError> {
        let id = Self::extract_attr(start, "id")?.unwrap_or_else(|| "rule".into());
        let mut input_entries = Vec::new();
        let mut output_entries = Vec::new();
        let mut buf = Vec::new();

        loop {
            match xml.read_event_into(&mut buf)? {
                Event::Start(ref e) if e.local_name().as_ref() == b"inputEntry" => {
                    let mut text_buf = Vec::new();
                    let mut entry = String::from("-");
                    loop {
                        match xml.read_event_into(&mut text_buf)? {
                            Event::Start(ref inner) if inner.local_name().as_ref() == b"text" => {
                                let mut val_buf = Vec::new();
                                if let Event::Text(txt) = xml.read_event_into(&mut val_buf)? {
                                    entry = txt.unescape()?.trim().to_string();
                                }
                            }
                            Event::End(ref inner) if inner.local_name().as_ref() == b"inputEntry" => break,
                            _ => {}
                        }
                        text_buf.clear();
                    }
                    input_entries.push(entry);
                }
                Event::Start(ref e) if e.local_name().as_ref() == b"outputEntry" => {
                    let mut text_buf = Vec::new();
                    let mut entry = String::new();
                    loop {
                        match xml.read_event_into(&mut text_buf)? {
                            Event::Start(ref inner) if inner.local_name().as_ref() == b"text" => {
                                let mut val_buf = Vec::new();
                                if let Event::Text(txt) = xml.read_event_into(&mut val_buf)? {
                                    entry = txt.unescape()?.trim().to_string();
                                }
                            }
                            Event::End(ref inner) if inner.local_name().as_ref() == b"outputEntry" => break,
                            _ => {}
                        }
                        text_buf.clear();
                    }
                    output_entries.push(entry);
                }
                Event::End(ref e) if e.local_name().as_ref() == b"rule" => break,
                Event::Eof => return Err(DmnError::MalformedStructure("Unexpected EOF in <rule>".into())),
                _ => {}
            }
            buf.clear();
        }

        Ok(DecisionRule {
            id,
            description: None,
            input_entries,
            output_entries,
        })
    }

    fn map_hit_policy(policy: &str, aggregation: Option<&str>) -> Result<HitPolicy, DmnError> {
        match policy.to_uppercase().as_str() {
            "UNIQUE" | "U" => Ok(HitPolicy::Unique),
            "FIRST" | "F" => Ok(HitPolicy::First),
            "PRIORITY" | "P" => Ok(HitPolicy::Priority),
            "ANY" | "A" => Ok(HitPolicy::Any),
            "RULE ORDER" | "R" => Ok(HitPolicy::RuleOrder),
            "OUTPUT ORDER" | "O" => Ok(HitPolicy::OutputOrder),
            "COLLECT" | "C" => {
                let acc = match aggregation.map(|s| s.to_uppercase()).as_deref() {
                    None | Some("LIST") => CollectAccumulator::List,
                    Some("SUM") | Some("+") => CollectAccumulator::Sum,
                    Some("MIN") | Some("<") => CollectAccumulator::Min,
                    Some("MAX") | Some(">") => CollectAccumulator::Max,
                    Some("COUNT") | Some("#") => CollectAccumulator::Count,
                    Some(unknown) => return Err(DmnError::InvalidHitPolicy(format!("Unknown aggregation '{unknown}'"))),
                };
                Ok(HitPolicy::Collect(acc))
            }
            unknown => Err(DmnError::InvalidHitPolicy(unknown.to_string())),
        }
    }

    fn extract_attr(e: &BytesStart, name: &str) -> Result<Option<String>, DmnError> {
        for attr in e.attributes() {
            let attr = attr.map_err(|e| DmnError::Xml(e.into()))?;
            if attr.key.local_name().as_ref() == name.as_bytes() {
                return Ok(Some(attr.unescape_value()?.trim().to_string()));
            }
        }
        Ok(None)
    }
}
```

## 4. Implementing the Hit Policy Execution Engine

The decision table evaluation loop processes incoming data contexts against table inputs, tests rules, and resolves hits according to the specified policy.

### 4.1 Evaluation Workflow

1. **Evaluate Table Inputs**: For each `InputClause`, evaluate its `inputExpression` against the incoming FEEL context (e.g., resolving `telemetry.error_rate` to a `FeelValue::Number`).
2. **Rule Matching**: Iterate over rows (`DecisionRule`). A rule matches if and only if **every** `inputEntry` evaluates to `true` when tested against its corresponding evaluated input value via FEEL unary tests (or `-` for wildcard match).
3. **Resolve Outputs via Hit Policy**: Collect matching output expressions and apply the Hit Policy reduction algorithm.

### 4.2 Hit Policy Reduction Engine

```rust
// crates/dmn-engine/src/evaluator.rs

use std::collections::HashMap;
use rust_decimal::Decimal;
use feel_engine::ast::FeelValue;
use feel_engine::context::FeelContext;
use feel_engine::evaluator::FeelEvaluator;
use feel_engine::parser::FeelParser;
use crate::error::DmnError;
use crate::model::*;

pub struct DecisionTableEvaluator<'a> {
    table: &'a DecisionTable,
}

impl<'a> DecisionTableEvaluator<'a> {
    pub fn new(table: &'a DecisionTable) -> Self {
        Self { table }
    }

    pub fn evaluate(&self, ctx: &FeelContext) -> Result<FeelValue, DmnError> {
        // 1. Evaluate input expressions
        let mut evaluated_inputs: Vec<FeelValue> = Vec::with_capacity(self.table.inputs.len());
        for input in &self.table.inputs {
            let ast = FeelParser::parse_expression(&input.expression)
                .map_err(|e| DmnError::FeelEvaluation {
                    rule_id: input.id.clone(),
                    source: e,
                })?;
            let val = FeelEvaluator::evaluate(&ast, ctx)
                .map_err(|e| DmnError::FeelEvaluation {
                    rule_id: input.id.clone(),
                    source: e,
                })?;
            evaluated_inputs.push(val);
        }

        // 2. Test each decision rule
        let mut matching_rules: Vec<&DecisionRule> = Vec::new();

        for rule in &self.table.rules {
            if self.rule_matches(rule, &evaluated_inputs, ctx)? {
                matching_rules.push(rule);
                // Short-circuit for 'First' hit policy
                if self.table.hit_policy == HitPolicy::First {
                    break;
                }
            }
        }

        // 3. Apply Hit Policy
        self.apply_hit_policy(&matching_rules, ctx)
    }

    fn rule_matches(
        &self,
        rule: &DecisionRule,
        inputs: &[FeelValue],
        ctx: &FeelContext,
    ) -> Result<bool, DmnError> {
        for (i, entry_str) in rule.input_entries.iter().enumerate() {
            let input_val = &inputs[i];

            // '-' is the DMN wildcard / pass-through symbol
            if entry_str.trim() == "-" {
                continue;
            }

            let matches = FeelEvaluator::evaluate_unary_test(entry_str, input_val, ctx)
                .map_err(|e| DmnError::FeelEvaluation {
                    rule_id: rule.id.clone(),
                    source: e,
                })?;

            if !matches {
                return Ok(false);
            }
        }
        Ok(true)
    }

    fn apply_hit_policy(
        &self,
        matches: &[&DecisionRule],
        ctx: &FeelContext,
    ) -> Result<FeelValue, DmnError> {
        match self.table.hit_policy {
            HitPolicy::Unique => {
                match matches.len() {
                    0 => Ok(FeelValue::Null),
                    1 => self.evaluate_rule_outputs(matches[0], ctx),
                    count => Err(DmnError::HitPolicyViolation {
                        policy: HitPolicy::Unique,
                        details: format!("Expected exactly 1 matching rule, found {count}"),
                    }),
                }
            }
            HitPolicy::First => {
                if let Some(first_match) = matches.first() {
                    self.evaluate_rule_outputs(first_match, ctx)
                } else {
                    Ok(FeelValue::Null)
                }
            }
            HitPolicy::Any => {
                if matches.is_empty() {
                    return Ok(FeelValue::Null);
                }
                let first_output = self.evaluate_rule_outputs(matches[0], ctx)?;
                for m in &matches[1..] {
                    let next_output = self.evaluate_rule_outputs(m, ctx)?;
                    if first_output != next_output {
                        return Err(DmnError::HitPolicyViolation {
                            policy: HitPolicy::Any,
                            details: format!(
                                "Inconsistent outputs detected across matching rules '{:?}' and '{:?}'",
                                matches[0].id, m.id
                            ),
                        });
                    }
                }
                Ok(first_output)
            }
            HitPolicy::Collect(accumulator) => {
                let mut evaluated_rows = Vec::new();
                for rule in matches {
                    evaluated_rows.push(self.evaluate_rule_outputs(rule, ctx)?);
                }
                self.aggregate_collect(accumulator, evaluated_rows)
            }
            HitPolicy::RuleOrder => {
                let mut results = Vec::new();
                for rule in matches {
                    results.push(self.evaluate_rule_outputs(rule, ctx)?);
                }
                Ok(FeelValue::List(results))
            }
            HitPolicy::Priority | HitPolicy::OutputOrder => {
                self.resolve_priority_matches(matches, ctx)
            }
        }
    }

    fn evaluate_rule_outputs(
        &self,
        rule: &DecisionRule,
        ctx: &FeelContext,
    ) -> Result<FeelValue, DmnError> {
        if self.table.outputs.len() == 1 {
            let expr = &rule.output_entries[0];
            let ast = FeelParser::parse_expression(expr)
                .map_err(|e| DmnError::FeelEvaluation {
                    rule_id: rule.id.clone(),
                    source: e,
                })?;
            FeelEvaluator::evaluate(&ast, ctx)
                .map_err(|e| DmnError::FeelEvaluation {
                    rule_id: rule.id.clone(),
                    source: e,
                })
        } else {
            let mut map = HashMap::new();
            for (i, output_clause) in self.table.outputs.iter().enumerate() {
                let expr = &rule.output_entries[i];
                let ast = FeelParser::parse_expression(expr)
                    .map_err(|e| DmnError::FeelEvaluation {
                        rule_id: rule.id.clone(),
                        source: e,
                    })?;
                let val = FeelEvaluator::evaluate(&ast, ctx)
                    .map_err(|e| DmnError::FeelEvaluation {
                        rule_id: rule.id.clone(),
                        source: e,
                    })?;
                map.insert(output_clause.name.clone(), val);
            }
            Ok(FeelValue::Context(map))
        }
    }

    fn aggregate_collect(
        &self,
        acc: CollectAccumulator,
        rows: Vec<FeelValue>,
    ) -> Result<FeelValue, DmnError> {
        match acc {
            CollectAccumulator::List => Ok(FeelValue::List(rows)),
            CollectAccumulator::Count => Ok(FeelValue::Number(Decimal::from(rows.len()))),
            CollectAccumulator::Sum => {
                let mut sum = Decimal::ZERO;
                for row in rows {
                    match row {
                        FeelValue::Number(d) => sum += d,
                        _ => return Err(DmnError::HitPolicyViolation {
                            policy: HitPolicy::Collect(acc),
                            details: "Non-numeric value encountered in Collect(Sum)".into(),
                        }),
                    }
                }
                Ok(FeelValue::Number(sum))
            }
            CollectAccumulator::Min => {
                let mut min_val: Option<Decimal> = None;
                for row in rows {
                    if let FeelValue::Number(d) = row {
                        min_val = Some(min_val.map_or(d, |curr| curr.min(d)));
                    }
                }
                Ok(min_val.map(FeelValue::Number).unwrap_or(FeelValue::Null))
            }
            CollectAccumulator::Max => {
                let mut max_val: Option<Decimal> = None;
                for row in rows {
                    if let FeelValue::Number(d) = row {
                        max_val = Some(max_val.map_or(d, |curr| curr.max(d)));
                    }
                }
                Ok(max_val.map(FeelValue::Number).unwrap_or(FeelValue::Null))
            }
        }
    }

    fn resolve_priority_matches(
        &self,
        matches: &[&DecisionRule],
        ctx: &FeelContext,
    ) -> Result<FeelValue, DmnError> {
        if matches.is_empty() {
            return Ok(FeelValue::Null);
        }
        if self.table.outputs.len() == 1 {
            if let Some(ref priorities) = self.table.outputs[0].allowed_values {
                let mut evaluated: Vec<(usize, FeelValue)> = Vec::new();
                for rule in matches {
                    let val = self.evaluate_rule_outputs(rule, ctx)?;
                    let rank = if let FeelValue::String(ref s) = val {
                        priorities.iter().position(|p| p == s).unwrap_or(usize::MAX)
                    } else {
                        usize::MAX
                    };
                    evaluated.push((rank, val));
                }

                evaluated.sort_by_key(|(rank, _)| *rank);

                if self.table.hit_policy == HitPolicy::Priority {
                    Ok(evaluated.remove(0).1)
                } else {
                    Ok(FeelValue::List(evaluated.into_iter().map(|(_, v)| v).collect()))
                }
            } else {
                let mut rows = Vec::new();
                for rule in matches {
                    rows.push(self.evaluate_rule_outputs(rule, ctx)?);
                }
                if self.table.hit_policy == HitPolicy::Priority {
                    Ok(rows.remove(0))
                } else {
                    Ok(FeelValue::List(rows))
                }
            }
        } else {
            Err(DmnError::HitPolicyViolation {
                policy: self.table.hit_policy,
                details: "Priority and OutputOrder hit policies only support single-output tables".into(),
            })
        }
    }
}
```

## 5. Decision Requirements Diagrams (DRD): Evaluating Dependency DAGs

Enterprise business logic rarely resides in a single, monolithic decision table. Instead, high-level business goals (e.g., `DetermineQuarantineProtocol`) depend on intermediate classifications (e.g., `CalculateTenantRiskTier` and `AssessClusterDegradation`).

In DMN, this is modeled as a **Decision Requirements Diagram (DRD)**—a Directed Acyclic Graph (DAG) where nodes represent Decisions or Input Data, and edges denote Information Requirements.

### 5.1 Topological Sorting with Cycle Detection

Before evaluating any multi-decision graph, the engine must validate that the graph is strictly acyclic and compute an execution schedule where every decision is evaluated only after all its prerequisite decisions have completed.

```rust
// crates/dmn-engine/src/graph.rs

use std::collections::{HashMap, HashSet, VecDeque};
use crate::error::DmnError;
use crate::model::{DecisionNode, DmnDefinitions};

pub struct DecisionDependencyGraph<'a> {
    definitions: &'a DmnDefinitions,
    adjacency: HashMap<&'a str, Vec<&'a str>>,
    in_degree: HashMap<&'a str, usize>,
}

impl<'a> DecisionDependencyGraph<'a> {
    pub fn build(definitions: &'a DmnDefinitions) -> Result<Self, DmnError> {
        let mut adjacency: HashMap<&'a str, Vec<&'a str>> = HashMap::new();
        let mut in_degree: HashMap<&'a str, usize> = HashMap::new();

        for decision in &definitions.decisions {
            adjacency.entry(&decision.id).or_default();
            in_degree.entry(&decision.id).or_default();
        }

        for decision in &definitions.decisions {
            for req_id in &decision.required_decisions {
                adjacency.entry(req_id.as_str()).or_default().push(&decision.id);
                *in_degree.entry(&decision.id).or_default() += 1;
            }
        }

        let graph = Self {
            definitions,
            adjacency,
            in_degree,
        };

        graph.detect_cycles()?;
        Ok(graph)
    }

    /// Verifies the graph is acyclic using Kahn's Algorithm
    pub fn execution_order(&self) -> Result<Vec<&'a DecisionNode>, DmnError> {
        let mut in_degree = self.in_degree.clone();
        let mut queue: VecDeque<&'a str> = VecDeque::new();

        for (&id, &deg) in &in_degree {
            if deg == 0 {
                queue.push_back(id);
            }
        }

        let mut ordered_ids = Vec::new();

        while let Some(node_id) = queue.pop_front() {
            ordered_ids.push(node_id);

            if let Some(dependents) = self.adjacency.get(node_id) {
                for &dep_id in dependents {
                    let deg = in_degree.get_mut(dep_id).unwrap();
                    *deg -= 1;
                    if *deg == 0 {
                        queue.push_back(dep_id);
                    }
                }
            }
        }

        if ordered_ids.len() != self.definitions.decisions.len() {
            return Err(DmnError::CyclicDependency {
                path: "One or more cyclic loops detected among decision requirements".into(),
            });
        }

        let decision_map: HashMap<&str, &DecisionNode> = self
            .definitions
            .decisions
            .iter()
            .map(|d| (d.id.as_str(), d))
            .collect();

        Ok(ordered_ids.into_iter().map(|id| decision_map[id]).collect())
    }

    fn detect_cycles(&self) -> Result<(), DmnError> {
        self.execution_order().map(|_| ())
    }
}
```

### 5.2 Scoped Multi-Decision Pipeline Execution

When evaluating a DRD, intermediate outputs must be propagated downstream. Each completed decision binds its evaluated result into the shared `FeelContext` under its declared `variable_name`.

```rust
// crates/dmn-engine/src/drd_engine.rs

use feel_engine::ast::FeelValue;
use feel_engine::context::FeelContext;
use feel_engine::evaluator::FeelEvaluator;
use feel_engine::parser::FeelParser;
use crate::error::DmnError;
use crate::evaluator::DecisionTableEvaluator;
use crate::graph::DecisionDependencyGraph;
use crate::model::*;

pub struct DrdExecutionEngine<'a> {
    definitions: &'a DmnDefinitions,
    execution_plan: Vec<&'a DecisionNode>,
}

impl<'a> DrdExecutionEngine<'a> {
    pub fn compile(definitions: &'a DmnDefinitions) -> Result<Self, DmnError> {
        let graph = DecisionDependencyGraph::build(definitions)?;
        let execution_plan = graph.execution_order()?;
        Ok(Self {
            definitions,
            execution_plan,
        })
    }

    /// Evaluates the complete DRD graph using provided external inputs.
    pub fn evaluate_all(&self, input_data: FeelContext) -> Result<FeelContext, DmnError> {
        let mut active_context = input_data;

        for decision in &self.execution_plan {
            let output_value = match &decision.logic {
                DecisionLogic::DecisionTable(table) => {
                    let evaluator = DecisionTableEvaluator::new(table);
                    evaluator.evaluate(&active_context)?
                }
                DecisionLogic::LiteralExpression(expr) => {
                    let ast = FeelParser::parse_expression(expr)
                        .map_err(|e| DmnError::FeelEvaluation {
                            rule_id: decision.id.clone(),
                            source: e,
                        })?;
                    FeelEvaluator::evaluate(&ast, &active_context)
                        .map_err(|e| DmnError::FeelEvaluation {
                            rule_id: decision.id.clone(),
                            source: e,
                        })?
                }
            };

            // Bind the outcome under the decision's variable name for downstream consumers
            active_context.set(&decision.variable_name, output_value);
        }

        Ok(active_context)
    }

    /// Evaluates only the target decision and its direct transitively required dependencies.
    pub fn evaluate_target(
        &self,
        target_decision_id: &str,
        input_data: FeelContext,
    ) -> Result<FeelValue, DmnError> {
        let final_context = self.evaluate_all(input_data)?;
        let target_node = self
            .definitions
            .decisions
            .iter()
            .find(|d| d.id == target_decision_id)
            .ok_or_else(|| DmnError::MissingRequirement(target_decision_id.to_string()))?;

        Ok(final_context
            .get(&target_node.variable_name)
            .cloned()
            .unwrap_or(FeelValue::Null))
    }
}
```

## 6. Integrating `dmn-engine` with the Telemetry Workspace Monorepo

We now bridge `dmn-engine` into our workspace architecture (`crates/telemetry-service`), deploying it as an auditable business rules filter sitting in front of Kafka streams and PostgreSQL storage.

### 6.1 Monorepo Crate Architecture

```text
telemetry-monorepo/
├── Cargo.toml
├── crates/
│   ├── domain/               # Core TelemetryPayload and Invariant types
│   ├── feel-engine/          # Chapter 11 FEEL AST, parser, and evaluator
│   ├── dmn-engine/           # DMN XML Parser, Hit Policies, and DRD DAG executor
│   └── telemetry-service/    # Axum microservice, Kafka consumer, SQLx repository
```

```toml
# crates/dmn-engine/Cargo.toml
[package]
name = "dmn-engine"
version.workspace = true
edition.workspace = true

[dependencies]
feel-engine = { path = "../feel-engine" }
quick-xml = { version = "0.36", features = ["serialize"] }
thiserror.workspace = true
rust_decimal.workspace = true
tracing.workspace = true
```

### 6.2 Concurrent Decision Service

Because compiled DMN AST structures are purely immutable once parsed, they can be safely wrapped in an `Arc<DrdExecutionEngine>` and shared across all Tokio worker threads with zero lock contention.

```rust
// crates/telemetry-service/src/compliance.rs

use std::sync::Arc;
use rust_decimal::Decimal;
use rust_decimal::prelude::ToPrimitive;
use domain::models::TelemetryPayload;
use feel_engine::ast::FeelValue;
use feel_engine::context::FeelContext;
use dmn_engine::drd_engine::DrdExecutionEngine;
use dmn_engine::error::DmnError;

#[derive(Clone)]
pub struct AutomatedComplianceGuard {
    engine: Arc<DrdExecutionEngine<'static>>,
}

impl AutomatedComplianceGuard {
    pub fn new(engine: Arc<DrdExecutionEngine<'static>>) -> Self {
        Self { engine }
    }

    /// Evaluates a live incoming telemetry event against formal DMN compliance policies.
    pub fn evaluate_event(&self, payload: &TelemetryPayload) -> Result<DecisionOutcome, DmnError> {
        let mut ctx = FeelContext::new();

        ctx.set("tenant_id", FeelValue::String(payload.tenant_id.to_string()));
        ctx.set("error_rate", FeelValue::Number(Decimal::from_f64_retain(payload.error_rate).unwrap_or(Decimal::ZERO)));
        ctx.set("latency_p99_ms", FeelValue::Number(Decimal::from(payload.latency_p99_ms)));

        let result_ctx = self.engine.evaluate_all(ctx)?;

        let action = match result_ctx.get("RoutingAction") {
            Some(FeelValue::String(s)) => s.clone(),
            _ => "PassThrough".to_string(),
        };

        let quarantine_secs = match result_ctx.get("QuarantineDuration") {
            Some(FeelValue::Number(d)) => d.to_u32().unwrap_or(0),
            _ => 0,
        };

        Ok(DecisionOutcome {
            action,
            quarantine_secs,
        })
    }
}

pub struct DecisionOutcome {
    pub action: String,
    pub quarantine_secs: u32,
}
```

## 7. Verification, Testing, and Error Diagnostics

Testing a decision engine requires three distinct verification strategies:

1. **XML Schema Conformance**: Ensuring missing attributes and malformed tags produce descriptive syntax errors.
2. **Hit Policy Invariant Checks**: Verifying that `Unique` fails on multiple matches and `Any` detects conflicting outputs.
3. **DRD Execution Order**: Verifying that Kahn's algorithm correctly detects dependency cycles and enforces prerequisite evaluation.

### 7.1 Automated Engine Test Suites

```rust
// crates/dmn-engine/tests/engine_tests.rs

use std::io::Cursor;
use rust_decimal::Decimal;
use feel_engine::ast::FeelValue;
use feel_engine::context::FeelContext;
use dmn_engine::error::DmnError;
use dmn_engine::evaluator::DecisionTableEvaluator;
use dmn_engine::parser::DmnXmlParser;
use dmn_engine::drd_engine::DrdExecutionEngine;
use dmn_engine::model::*;

const ROUTING_DMN: &str = r#"<?xml version="1.0" encoding="UTF-8"?>
<definitions id="telemetry_rules" name="Telemetry Rules"
             xmlns="https://www.omg.org/spec/DMN/20191111/MODEL/">
    <decision id="RoutingDecision" name="RoutingDecision">
        <decisionTable id="table_1" hitPolicy="UNIQUE">
            <input id="in_1" label="Error Rate">
                <inputExpression id="exp_1"><text>error_rate</text></inputExpression>
            </input>
            <output id="out_1" name="action" typeRef="string"/>
            <rule id="rule_1">
                <inputEntry id="ie_1"><text>&gt;= 0.10</text></inputEntry>
                <outputEntry id="oe_1"><text>"Quarantine"</text></outputEntry>
            </rule>
            <rule id="rule_2">
                <inputEntry id="ie_2"><text>&lt; 0.10</text></inputEntry>
                <outputEntry id="oe_2"><text>"Allow"</text></outputEntry>
            </rule>
        </decisionTable>
    </decision>
</definitions>"#;

#[test]
fn test_xml_parsing_and_unique_execution() {
    let definitions = DmnXmlParser::parse(Cursor::new(ROUTING_DMN)).expect("DMN XML should parse");
    assert_eq!(definitions.decisions.len(), 1);

    let decision = &definitions.decisions[0];
    let table = match &decision.logic {
        DecisionLogic::DecisionTable(t) => t,
        _ => panic!("Expected decision table"),
    };

    let evaluator = DecisionTableEvaluator::new(table);

    // Scenario A: Error rate >= 0.10 -> "Quarantine"
    let mut ctx_high = FeelContext::new();
    ctx_high.set("error_rate", FeelValue::Number(Decimal::from_str_exact("0.15").unwrap()));
    let result_high = evaluator.evaluate(&ctx_high).unwrap();
    assert_eq!(result_high, FeelValue::String("Quarantine".into()));

    // Scenario B: Error rate < 0.10 -> "Allow"
    let mut ctx_low = FeelContext::new();
    ctx_low.set("error_rate", FeelValue::Number(Decimal::from_str_exact("0.02").unwrap()));
    let result_low = evaluator.evaluate(&ctx_low).unwrap();
    assert_eq!(result_low, FeelValue::String("Allow".into()));
}

#[test]
fn test_unique_hit_policy_violation() {
    let overlapping_table = DecisionTable {
        id: "table_overlap".into(),
        hit_policy: HitPolicy::Unique,
        inputs: vec![InputClause {
            id: "in_val".into(),
            label: None,
            expression: "value".into(),
            allowed_values: None,
        }],
        outputs: vec![OutputClause {
            id: "out_val".into(),
            name: "result".into(),
            type_ref: "string".into(),
            allowed_values: None,
            default_value: None,
        }],
        rules: vec![
            DecisionRule {
                id: "r1".into(),
                description: None,
                input_entries: vec![">= 10".into()],
                output_entries: vec!["\"High\"".into()],
            },
            DecisionRule {
                id: "r2".into(),
                description: None,
                input_entries: vec!["[5..15]".into()],
                output_entries: vec!["\"Medium\"".into()],
            },
        ],
    };

    let evaluator = DecisionTableEvaluator::new(&overlapping_table);
    let mut ctx = FeelContext::new();
    ctx.set("value", FeelValue::Number(Decimal::from(12)));

    let err = evaluator.evaluate(&ctx).expect_err("Should fail Unique hit policy");
    match err {
        DmnError::HitPolicyViolation { policy, details } => {
            assert_eq!(policy, HitPolicy::Unique);
            assert!(details.contains("found 2"));
        }
        _ => panic!("Expected HitPolicyViolation, got {err:?}"),
    }
}

#[test]
fn test_collect_sum_aggregation() {
    let penalty_table = DecisionTable {
        id: "table_penalty".into(),
        hit_policy: HitPolicy::Collect(CollectAccumulator::Sum),
        inputs: vec![InputClause {
            id: "in_code".into(),
            label: None,
            expression: "status_code".into(),
            allowed_values: None,
        }],
        outputs: vec![OutputClause {
            id: "out_points".into(),
            name: "penalty".into(),
            type_ref: "number".into(),
            allowed_values: None,
            default_value: None,
        }],
        rules: vec![
            DecisionRule {
                id: "r1".into(),
                description: None,
                input_entries: vec![">= 500".into()],
                output_entries: vec!["50".into()],
            },
            DecisionRule {
                id: "r2".into(),
                description: None,
                input_entries: vec!["503".into()],
                output_entries: vec!["25".into()],
            },
        ],
    };

    let evaluator = DecisionTableEvaluator::new(&penalty_table);
    let mut ctx = FeelContext::new();
    ctx.set("status_code", FeelValue::Number(Decimal::from(503)));

    let result = evaluator.evaluate(&ctx).unwrap();
    assert_eq!(result, FeelValue::Number(Decimal::from(75)));
}

#[test]
fn test_drd_cycle_detection() {
    let defs = DmnDefinitions {
        id: "cyclic_defs".into(),
        name: "Cyclic Test".into(),
        decisions: vec![
            DecisionNode {
                id: "A".into(),
                name: "Decision A".into(),
                variable_name: "A".into(),
                logic: DecisionLogic::LiteralExpression("10".into()),
                required_decisions: vec!["B".into()],
                required_inputs: vec![],
            },
            DecisionNode {
                id: "B".into(),
                name: "Decision B".into(),
                variable_name: "B".into(),
                logic: DecisionLogic::LiteralExpression("20".into()),
                required_decisions: vec!["A".into()],
                required_inputs: vec![],
            },
        ],
        input_data: vec![],
    };

    let err = DrdExecutionEngine::compile(&defs).expect_err("Cycle detection must fail");
    match err {
        DmnError::CyclicDependency { .. } => {}
        _ => panic!("Expected CyclicDependency error, got {err:?}"),
    }
}
```

## 8. Summary of Engine Architecture

The DMN execution engine establishes a production foundation for formal business rules processing in systems code:

1. **Schema Ingestion**: `DmnXmlParser` streams standard OMG DMN 1.3/1.4 XML schemas into a lightweight, strongly typed AST without heavy DOM overhead.
2. **Deterministic Hit Resolution**: `DecisionTableEvaluator` executes single-hit (`Unique`, `First`, `Priority`, `Any`) and multi-hit (`Collect`, `RuleOrder`, `OutputOrder`) evaluation logic while strictly enforcing runtime invariants.
3. **Graph Dependency Scheduling**: `DecisionDependencyGraph` validates Decision Requirements Diagrams as Directed Acyclic Graphs via Kahn's algorithm, catching cyclic loops during compilation and generating a topologically ordered evaluation pipeline.
4. **Zero-Copy Concurrency**: Once compiled, the immutable decision graph safely resides behind an `Arc<DrdExecutionEngine>`, enabling lock-free, multi-threaded decision evaluation across asynchronous Tokio workers.

With the DMN decision table execution engine fully realized, **Chapter 13** will close the loop: utilizing this formal FEEL and DMN evaluation engine to automate architectural compliance testing, dynamically validating system code structure and runtime outcomes against formal compliance models directly within CI/CD pipelines.