# [Project Name] -- Task List

## Proof of Concept: [Riskiest Assumption Description]

**Riskiest Assumption:** [one sentence -- what we believe but have not proven]
**Success Criteria:** [binary pass/fail -- no ambiguity]
**Estimated Time:** [1-2 hours of agent work]
**Pivot Plan:** [what to do if PoC fails -- alternative approach, reduced scope, or abandon]

- [ ] [PoC task 1] -- acceptance: `[binary verifiable statement]`
- [ ] [PoC task 2] -- acceptance: `[binary verifiable statement]`
- [ ] [PoC validation] -- acceptance: `success criteria met: [restate criteria]`

**PoC Result:** [PASS / FAIL -- filled in after execution]

---

## Phase 1: [Name] (depends on: PoC success)

**Goal:** [one sentence describing what this phase achieves]
**Deliverable:** [verifiable output -- "X file exists with Y content" or "Z command returns expected result"]
**Estimated Agent Time:** [5-15 minutes]
**Scope IN:** [what to build in this phase]
**Scope OUT / MUST NOT:** [what this phase must NOT do -- explicit exclusions to prevent scope creep]
**Verification:** [how to confirm this phase is complete -- command to run, file to check, test to pass]

- [ ] [task description] -- acceptance: `[predicate from PRD acceptance criteria]`
- [ ] [task description] -- acceptance: `[predicate from PRD acceptance criteria]`
- [ ] [task description] -- acceptance: `[predicate from PRD acceptance criteria]`

**Phase 1 Status:** [NOT STARTED / IN PROGRESS / COMPLETE]

---

## Phase 2: [Name] (depends on: Phase 1)

**Goal:** [one sentence]
**Deliverable:** [verifiable output]
**Estimated Agent Time:** [5-15 minutes]
**Scope IN:** [what to build]
**Scope OUT / MUST NOT:** [explicit exclusions]
**Verification:** [how to confirm complete]

- [ ] [task] -- acceptance: `[predicate]`
- [ ] [task] -- acceptance: `[predicate]`

**Phase 2 Status:** [NOT STARTED / IN PROGRESS / COMPLETE]

---

## Phase 3A: [Name] (depends on: Phase 2) -- PARALLEL with Phase 3B

**Goal:** [one sentence]
**Deliverable:** [verifiable output]
**Estimated Agent Time:** [5-15 minutes]
**File Ownership:** [which files this agent owns -- other files are read-only]
**Scope IN:** [what to build]
**Scope OUT / MUST NOT:** [explicit exclusions -- include "do not modify files owned by Phase 3B agent"]
**Verification:** [how to confirm complete]

- [ ] [task] -- acceptance: `[predicate]`
- [ ] [task] -- acceptance: `[predicate]`

**Phase 3A Status:** [NOT STARTED / IN PROGRESS / COMPLETE]

---

## Phase 3B: [Name] (depends on: Phase 2) -- PARALLEL with Phase 3A

**Goal:** [one sentence]
**Deliverable:** [verifiable output]
**Estimated Agent Time:** [5-15 minutes]
**File Ownership:** [which files this agent owns -- other files are read-only]
**Scope IN:** [what to build]
**Scope OUT / MUST NOT:** [explicit exclusions -- include "do not modify files owned by Phase 3A agent"]
**Verification:** [how to confirm complete]

- [ ] [task] -- acceptance: `[predicate]`
- [ ] [task] -- acceptance: `[predicate]`

**Review Gate:** [human review and merge of 3A + 3B before proceeding to Phase 4]

**Phase 3B Status:** [NOT STARTED / IN PROGRESS / COMPLETE]

---

## Phase 4: [Name] (depends on: Phase 3A + Phase 3B merged)

**Goal:** [one sentence]
**Deliverable:** [verifiable output]
**Estimated Agent Time:** [5-15 minutes]
**Scope IN:** [what to build]
**Scope OUT / MUST NOT:** [explicit exclusions]
**Verification:** [how to confirm complete]

- [ ] [task] -- acceptance: `[predicate]`
- [ ] [task] -- acceptance: `[predicate]`

**Phase 4 Status:** [NOT STARTED / IN PROGRESS / COMPLETE]

---

## Phase 5: [Name] (depends on: Phase 4)

**Goal:** [one sentence]
**Deliverable:** [verifiable output]
**Estimated Agent Time:** [5-15 minutes]
**Scope IN:** [what to build]
**Scope OUT / MUST NOT:** [explicit exclusions]
**Verification:** [how to confirm complete]

- [ ] [task] -- acceptance: `[predicate]`
- [ ] [task] -- acceptance: `[predicate]`

**Phase 5 Status:** [NOT STARTED / IN PROGRESS / COMPLETE]

---

[Add or remove phases as needed. Keep each phase at 5-15 minutes of agent time.]

---

## Coverage Check

Every P0 feature from the PRD must appear in at least one phase. Zero gaps allowed.

| P0 Feature | PRD Section | Phase(s) | Task(s) | Status |
|-----------|-------------|----------|---------|--------|
| [feature name] | [PRD section #] | [Phase N] | [task references] | [not started / in progress / complete] |
| [feature name] | [PRD section #] | [Phase N] | [task references] | [status] |
| [feature name] | [PRD section #] | [Phase N, Phase M] | [task references] | [status] |

**Coverage:** [X] / [X] P0 features assigned (must be 100%)

---

## Notes

- Each task's acceptance predicate maps directly to a PRD acceptance criterion
- Phase scope boundaries are enforced -- if a task does not belong to the current phase, skip it
- Parallel phases (e.g., 3A/3B) require a human review gate before the next sequential phase
- If a task is blocked, document the blocker and move to the next unblocked task in the same phase

---

*Generated by PRD Creator v2.0*
*Template version: 1.0.0*
