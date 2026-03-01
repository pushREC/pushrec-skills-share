# [Project Name] -- Product Requirements Document

## Document Info

| Field | Value |
|-------|-------|
| Version | [semver, e.g., 1.0.0] |
| Status | [DRAFT / REVIEW / APPROVED] |
| Created | [YYYY-MM-DD] |
| Last Updated | [YYYY-MM-DD] |
| Project Type | [TYPE classification from Phase 1, e.g., WEB + API] |
| Complexity Score | [from Phase 2: stakeholders x uncertainty x stakes] |
| PoC Target | [riskiest assumption from Phase 2] |

---

## 1. Problem Statement

[One sentence, user-validated in Phase 0. Must pass the "so what?" test -- if you remove this sentence, someone loses something concrete.]

### Success Definition

| Metric | Target | Measurement Method | Timeframe |
|--------|--------|--------------------|-----------|
| [e.g., Active users] | [e.g., 50] | [e.g., Analytics dashboard count] | [e.g., 30 days post-launch] |
| [e.g., Task completion rate] | [e.g., 90%] | [e.g., E2E test pass rate] | [e.g., Per release] |
| [e.g., Response latency] | [e.g., <200ms p95] | [e.g., Server monitoring] | [e.g., Ongoing] |

### Failure Definition (Inversion)

[What would make this project a failure? From Phase 0 inversion exercise.]

---

## 2. Stakeholders and Personas

### Persona 1: [Name]

- **JTBD:** When [SITUATION], I want to [MOTIVATION], so I can [OUTCOME].
- **Pain points:** [specific frustrations from current state, Phase 1]
- **Current workaround:** [what they do today]
- **Technical comfort:** [non-technical / technical / developer]

### Persona 2: [Name]

- **JTBD:** When [SITUATION], I want to [MOTIVATION], so I can [OUTCOME].
- **Pain points:** [specific frustrations]
- **Current workaround:** [what they do today]
- **Technical comfort:** [level]

### Persona 3: [Name] (if applicable)

[Same structure]

---

## 3. Scope

### P0 -- Must Have (MVP)

| # | Feature | Persona | JTBD Mapping |
|---|---------|---------|-------------|
| 1 | [feature name] | [which persona] | [which JTBD it fulfills] |
| 2 | [feature name] | [which persona] | [which JTBD it fulfills] |

### P1 -- Should Have (Post-MVP)

| # | Feature | Rationale for Deferral |
|---|---------|----------------------|
| 1 | [feature] | [why not MVP] |

### OUT -- Explicitly Excluded

| # | Exclusion | Reason |
|---|----------|--------|
| 1 | [thing we are NOT building] | [why excluded] |

---

## 4. Constraints

| Category | Constraint | Impact on Architecture |
|----------|-----------|----------------------|
| Timeline | [ship date or duration] | [what this forces] |
| Budget | [resources available] | [what this limits] |
| Technical | [required stack, existing systems] | [what this dictates] |
| Regulatory | [compliance requirements] | [what this adds] |
| Team | [who implements: solo agent, team, human devs] | [what this means for phases] |

---

## 5. Architecture Decisions

| # | Decision | Choice | Rationale | Alternatives Rejected | If Wrong Watch For | Confidence |
|---|----------|--------|-----------|----------------------|-------------------|------------|
| AD-1 | [decision area] | [what was chosen] | [why] | [what was considered and rejected, with reason] | [early warning signals] | [high/medium/low] |
| AD-2 | [decision area] | [what was chosen] | [why] | [rejected alternatives] | [warning signals] | [level] |

---

## 6. Technology Stack

| Component | Technology | Version | Rationale |
|-----------|-----------|---------|-----------|
| [e.g., Runtime] | [e.g., Node.js] | [e.g., 20 LTS] | [e.g., Team familiarity, ecosystem] |
| [e.g., Framework] | [e.g., Next.js] | [e.g., 15.x] | [e.g., SSR + API routes] |
| [e.g., Database] | [e.g., Convex] | [e.g., latest] | [e.g., Real-time, zero-config] |
| [e.g., Testing] | [e.g., Vitest] | [e.g., 2.x] | [e.g., Fast, ESM-native] |

---

## 7. Entity Model

### [Entity Name]

**Definition:** [plain language, one sentence]

**Attributes:**

| Attribute | Type | Required | Constraints | Default | Description |
|-----------|------|----------|-------------|---------|-------------|
| id | string | yes | unique, auto-generated | -- | Primary identifier |
| [name] | [type] | [yes/no] | [validation rules] | [default or --] | [what it represents] |

**States:**

```
[State A] ---(event / guard: condition)--> [State B]
                                           action: [side effect]
```

| State | Description | Valid Transitions |
|-------|-------------|------------------|
| [state] | [meaning] | [list of states reachable from here] |

**Relationships:**

| Related Entity | Type | Cardinality | Description |
|---------------|------|-------------|-------------|
| [entity] | [1:1 / 1:N / N:N] | [e.g., "each User has many Posts"] | [context] |

**Lifecycle:** Created when [trigger] -> Modified when [events] -> Archived/deleted when [condition]

**Access Control:**

| Operation | Who | Condition |
|-----------|-----|-----------|
| Create | [role/persona] | [guard] |
| Read | [role/persona] | [guard] |
| Update | [role/persona] | [guard] |
| Delete | [role/persona] | [guard] |

[Repeat Entity section for each entity]

---

## 8. Feature Specifications

### Feature: [Name]

**Description:** [plain language, what this feature does and why]

**Acceptance Criteria:**

```yaml
- predicate: "[machine-verifiable statement]"
  when: "[triggering condition]"
  test_level: [unit / integration / e2e]

- predicate: "[machine-verifiable statement]"
  when: "[triggering condition]"
  test_level: [unit / integration / e2e]
```

**Input/Output Example:**

```yaml
- input: { field: "value", field2: "value2" }
  output: { result: "expected", status: 200 }

- input: { field: "invalid" }
  output: { error: "Validation failed: field must be ...", status: 400 }
```

**Non-Functional Requirements:**

| Category | Specification | Measurement |
|----------|--------------|-------------|
| Performance | [e.g., response <200ms p95] | [e.g., load test at 100 concurrent] |
| Reliability | [e.g., retry 3x on failure] | [e.g., chaos testing] |
| Security | [e.g., input sanitized, auth required] | [e.g., unit test with injection payloads] |

[Repeat Feature section for each P0 feature]

---

## 9. External Dependencies

| Dependency | Type | Status | Auth Required | Docs Location | Rate Limits | Blocking |
|-----------|------|--------|---------------|---------------|-------------|----------|
| [name] | [API / Service / Library] | [VERIFIED / CONTEXT REQUIRED] | [API key / OAuth / none] | [path to docs] | [requests/min or n/a] | [yes / no] |

### Setup Instructions (per dependency)

**[Dependency Name]:**
1. [Step-by-step to get credentials]
2. [Where to store them]
3. [How to verify access]

---

## 10. Data Architecture

[Reference: specs/data-architecture.md for full schema definitions]

### Summary

| Entity | Storage | Key Indexes | Access Pattern |
|--------|---------|-------------|---------------|
| [entity] | [table/collection/file] | [indexed fields] | [read-heavy / write-heavy / balanced] |

---

## 11. Test Specifications

[Reference: specs/test-specifications.md for full test specs]

### Coverage Summary

| Level | Count | Coverage Target |
|-------|-------|----------------|
| Unit | [n] | 100% of acceptance criteria |
| Integration | [n] | All flows from Phase 4 |
| E2E | [n] | All critical user paths |

---

## 12. Sprint Plan

[Reference: tasks.md for task-level detail]

### Phase Overview

| Phase | Name | Agent Time | Depends On | Deliverable |
|-------|------|-----------|------------|-------------|
| PoC | [assumption test] | [1-2 hrs] | -- | [binary pass/fail] |
| 1 | [name] | [5-15 min] | PoC | [deliverable] |
| 2 | [name] | [5-15 min] | Phase 1 | [deliverable] |

---

## Decision Log

| Date | Decision ID | Decision | Rationale | Section Affected |
|------|------------|----------|-----------|-----------------|
| [YYYY-MM-DD] | DEC-001 | [what was decided] | [why] | [which PRD section changed] |

---

## Glossary

| Term | Definition |
|------|-----------|
| [domain term] | [precise definition as used in this project] |

---

*Generated by PRD Creator v2.0*
*Template version: 1.0.0*
