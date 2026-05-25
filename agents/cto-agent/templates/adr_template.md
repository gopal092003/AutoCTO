# Architecture Decision Record

- **ADR ID:** ADR-{{ adr_id }}
- **Title:** {{ title }}
- **Status:** {{ status }}
- **Date:** {{ date }}
- **Authors:** {{ authors }}
- **Domain:** {{ domain }}
- **Priority:** {{ priority }}
- **Related Objectives:** {{ related_objectives }}

---

# Context

## Problem Statement

{{ problem_statement }}

## Business Context

{{ business_context }}

## Technical Context

{{ technical_context }}

## Constraints

{% for constraint in constraints %}
- {{ constraint }}
{% endfor %}

## Assumptions

{% for assumption in assumptions %}
- {{ assumption }}
{% endfor %}

---

# Decision

## Selected Architecture

{{ selected_architecture }}

## Decision Summary

{{ decision_summary }}

## Key Design Principles

{% for principle in design_principles %}
- {{ principle }}
{% endfor %}

## Architectural Drivers

| Driver | Description | Priority |
|---|---|---|
{% for driver in architectural_drivers %}
| {{ driver.name }} | {{ driver.description }} | {{ driver.priority }} |
{% endfor %}

---

# System Design

## High-Level Architecture

```text
{{ high_level_architecture }}