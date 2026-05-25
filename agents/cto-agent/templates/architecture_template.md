# System Architecture Specification

- **Architecture ID:** ARCH-{{ architecture_id }}
- **System Name:** {{ system_name }}
- **Version:** {{ version }}
- **Status:** {{ status }}
- **Domain:** {{ domain }}
- **Prepared By:** {{ prepared_by }}
- **Date:** {{ date }}

---

# Executive Summary

{{ executive_summary }}

---

# Objectives

## Business Objectives

{% for objective in business_objectives %}
- {{ objective }}
{% endfor %}

## Technical Objectives

{% for objective in technical_objectives %}
- {{ objective }}
{% endfor %}

## Success Criteria

{% for criterion in success_criteria %}
- {{ criterion }}
{% endfor %}

---

# Architecture Principles

{% for principle in architecture_principles %}
- {{ principle }}
{% endfor %}

---

# System Overview

## Context Diagram

```text
{{ context_diagram }}