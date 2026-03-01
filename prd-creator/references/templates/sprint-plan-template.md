# [Project Name] -- Sprint Plan

## Proof of Concept

**Riskiest Assumption:** [the single thing that, if wrong, invalidates the entire approach]
**Why This is Riskiest:** [what makes this the top risk -- e.g., unproven API, unknown performance, untested integration]
**Spike Duration:** [1-2 hours of agent time]
**Success Criteria:** [binary -- pass or fail, no partial credit]
**If Passes:** proceed to Phase 1
**If Fails:** [specific pivot -- alternative approach A, reduced scope B, or abandon C]

### PoC Tasks

1. [Minimal task to test the assumption]
2. [Verification step with binary outcome]

---

## MVP Phases

### Phase 1: [Name] (Sequential)

- **Goal:** [one sentence -- what this phase achieves]
- **Depends On:** PoC success
- **Deliverable:** [verifiable artifact -- file, passing test, working endpoint]
- **Agent Time:** [5-15 min]
- **Scope IN:** [bullet list of what to build]
- **Scope OUT / MUST NOT:**
  - [explicit exclusion 1 -- prevents scope creep]
  - [explicit exclusion 2]
- **Verification:** [command to run, file to inspect, test to pass]
- **Key Risks:** [what could go wrong in this phase]

### Phase 2: [Name] (Sequential)

- **Goal:** [one sentence]
- **Depends On:** Phase 1
- **Deliverable:** [verifiable]
- **Agent Time:** [5-15 min]
- **Scope IN:** [what to build]
- **Scope OUT / MUST NOT:**
  - [exclusion 1]
  - [exclusion 2]
- **Verification:** [how to confirm]
- **Key Risks:** [risks]

### Phase 3A + 3B: [Names] (Parallel)

**Parallel Execution Rules:**
- These phases run simultaneously on separate agents
- Each agent works in an isolated git worktree
- File ownership prevents merge conflicts (see table below)
- Human review gate required before merging and proceeding

| Agent | Phase | Owns (read-write) | Shared (read-only) |
|-------|-------|-------------------|-------------------|
| Agent 1 | 3A: [name] | [file paths] | [shared paths] |
| Agent 2 | 3B: [name] | [file paths] | [shared paths] |

**Phase 3A: [Name]**
- **Goal:** [one sentence]
- **Depends On:** Phase 2
- **Deliverable:** [verifiable]
- **Agent Time:** [5-15 min]
- **Scope IN:** [what to build]
- **Scope OUT / MUST NOT:**
  - [exclusion -- include "do not modify files owned by 3B"]
- **Verification:** [how to confirm]

**Phase 3B: [Name]**
- **Goal:** [one sentence]
- **Depends On:** Phase 2
- **Deliverable:** [verifiable]
- **Agent Time:** [5-15 min]
- **Scope IN:** [what to build]
- **Scope OUT / MUST NOT:**
  - [exclusion -- include "do not modify files owned by 3A"]
- **Verification:** [how to confirm]

**Merge Point:** Human reviews both branches, resolves any conflicts, merges to main.

### Phase 4: [Name] (Sequential)

- **Goal:** [one sentence]
- **Depends On:** Phase 3A + 3B merged
- **Deliverable:** [verifiable]
- **Agent Time:** [5-15 min]
- **Scope IN:** [what to build]
- **Scope OUT / MUST NOT:**
  - [exclusion]
- **Verification:** [how to confirm]

### Phase 5: [Name] (Sequential)

- **Goal:** [one sentence]
- **Depends On:** Phase 4
- **Deliverable:** [verifiable]
- **Agent Time:** [5-15 min]
- **Scope IN:** [what to build]
- **Scope OUT / MUST NOT:**
  - [exclusion]
- **Verification:** [how to confirm]

---

## Dependency Graph

```mermaid
graph TD
  PoC[PoC: Riskiest Assumption] --> P1[Phase 1: Data Foundation]
  P1 --> P2[Phase 2: Core Logic]
  P2 --> P3A[Phase 3A: Component A]
  P2 --> P3B[Phase 3B: Component B]
  P3A --> GATE{Human Review Gate}
  P3B --> GATE
  GATE --> P4[Phase 4: Integration]
  P4 --> P5[Phase 5: Testing + Polish]
```

Verify: no cycles exist. Every phase has at least one dependency (except PoC). Every P0 feature appears in at least one phase.

---

## Claude Code Wave Configuration

```yaml
waves:
  - name: "Wave 1: Foundation"
    agents: 1
    phases: [PoC, P1]
    isolation: worktree
    notes: "Sequential -- single agent builds data foundation"

  - name: "Wave 2: Core"
    agents: 1
    phases: [P2]
    sync_before: "git fetch origin main && git merge --ff-only origin/main"
    notes: "Sequential -- core logic depends on foundation"

  - name: "Wave 3: Parallel Build"
    agents: 2  # or N, matching parallel phase count
    phases: [P3A, P3B]
    isolation: worktree
    file_ownership:
      agent-1:
        owns: ["path/to/component-a/"]
        readonly: ["shared/types/", "shared/utils/"]
      agent-2:
        owns: ["path/to/component-b/"]
        readonly: ["shared/types/", "shared/utils/"]
    review_gate: "human review + merge before next wave"
    notes: "Parallel -- agents work in isolated worktrees with owned file boundaries"

  - name: "Wave 4: Integration + Polish"
    agents: 1
    phases: [P4, P5]
    sync_before: "git fetch origin main && git merge --ff-only origin/main"
    notes: "Sequential -- integrate parallel work, then test and polish"
```

---

## Coverage Matrix

Every P0 feature from the PRD must appear in at least one phase. Zero gaps.

| P0 Feature | PRD Section | Phase | Acceptance Criteria | Test Spec |
|-----------|-------------|-------|-------------------|-----------|
| [feature] | [section #] | [Phase N] | [predicate from PRD] | [test name from spec] |
| [feature] | [section #] | [Phase N] | [predicate] | [test name] |
| [feature] | [section #] | [Phase N, M] | [predicate] | [test name] |

**Coverage:** [X] / [X] P0 features assigned (must be 100%)

---

## Timeline Summary

| Phase | Agent Time | Cumulative | Blocker Risk |
|-------|-----------|-----------|-------------|
| PoC | [time] | [time] | [risk level] |
| Phase 1 | [time] | [time] | [risk level] |
| Phase 2 | [time] | [time] | [risk level] |
| Phase 3A+3B | [time] (parallel) | [time] | [risk level] |
| Phase 4 | [time] | [time] | [risk level] |
| Phase 5 | [time] | [time] | [risk level] |
| **Total** | **[time]** | | |

---

*Generated by PRD Creator v2.0*
*Template version: 1.0.0*
