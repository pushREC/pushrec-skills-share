# 25-Point Completeness Audit

Run this checklist in Phase 12 after all project files are generated. Every item must pass or have a documented exception approved by the user.

---

## Phase 0: First Principles Decomposition (3 items)

- [ ] **1. Problem statement exists and is user-validated**
  - Location: PRD.md Section 1
  - Pass: One sentence, confirmed by user in conversation. Not a solution description.
  - Fail: Missing, multi-sentence, describes a feature instead of a problem, or unconfirmed.

- [ ] **2. Success definition is measurable**
  - Location: PRD.md Section 1, Success Definition table
  - Pass: At least 2 metrics with numeric targets, measurement methods, and timeframes.
  - Fail: Vague ("users are happy"), missing measurement method, or no timeframe.

- [ ] **3. Failure definition exists (inversion)**
  - Location: PRD.md Section 1, Failure Definition
  - Pass: At least 2 concrete failure scenarios identified from Phase 0 inversion exercise.
  - Fail: Missing or generic ("project does not succeed").

---

## Phase 1: Problem Space + Classification (4 items)

- [ ] **4. Personas with JTBD statements**
  - Location: PRD.md Section 2
  - Pass: 2-3 personas, each with "When [situation], I want to [motivation], so I can [outcome]" format. User-confirmed.
  - Fail: Missing JTBD, fewer than 2 personas, or unconfirmed.

- [ ] **5. Constraints documented**
  - Location: PRD.md Section 4
  - Pass: Timeline, budget, technical, regulatory, and team constraints all addressed (even if "none" for some).
  - Fail: Any constraint category missing or left blank.

- [ ] **6. Scope boundaries defined (IN/OUT/LATER)**
  - Location: PRD.md Section 3
  - Pass: P0, P1, and OUT sections all populated. User confirmed scope boundaries.
  - Fail: OUT section empty (every project excludes something), or unconfirmed boundaries.

- [ ] **7. Project type classified and confirmed**
  - Location: PRD.md Document Info table
  - Pass: TYPE classification present, user confirmed in conversation.
  - Fail: Missing, or user was never asked to confirm.

---

## Phase 2: Solution Space (3 items)

- [ ] **8. Architecture decisions with rationale**
  - Location: PRD.md Section 5
  - Pass: Every decision has: choice, rationale, alternatives rejected, "if wrong watch for", confidence level.
  - Fail: Missing rationale, no alternatives considered, or no early warning signals.

- [ ] **9. Technology stack selected and justified**
  - Location: PRD.md Section 6
  - Pass: Every component has technology, version (pinned), and rationale. User approved.
  - Fail: Versions unpinned ("latest"), rationale missing, or user not consulted.

- [ ] **10. Riskiest assumption identified**
  - Location: PRD.md Document Info (PoC Target) and tasks.md PoC section
  - Pass: Single assumption identified, becomes PoC target with binary success criteria.
  - Fail: No PoC, or PoC target is not the riskiest assumption.

---

## Phase 3: Information Architecture (2 items)

- [ ] **11. Entity model with states and transitions**
  - Location: PRD.md Section 7
  - Pass: Every entity has: definition, attributes (typed), states (with valid transitions), relationships (with cardinality), lifecycle, access control.
  - Fail: Any entity missing states or transitions, attributes untyped, or relationships undefined.

- [ ] **12. Data flow mapped**
  - Location: PRD.md Section 7 (or specs/architecture.md)
  - Pass: Origin, flow, and consumption documented for all data paths. Derived vs stored distinguished.
  - Fail: Data flow not documented, or derived fields treated as stored.

---

## Phase 4: Flow Mapping (2 items)

- [ ] **13. All flows including error paths**
  - Location: PRD.md Section 8 (feature specs) and specs/architecture.md
  - Pass: Every feature has happy path, error paths, and edge cases documented. Boundary crossings identified.
  - Fail: Only happy paths documented, or error handling says "handle errors appropriately."

- [ ] **14. User validated flows with walkthrough**
  - Location: Conversation record
  - Pass: At least 2 concrete scenarios walked through with user during Phase 4.
  - Fail: Flows were generated without user validation.

---

## Phase 5: External Dependencies (2 items)

- [ ] **15. Dependencies VERIFIED or marked CONTEXT REQUIRED**
  - Location: PRD.md Section 9
  - Pass: Every dependency has status (VERIFIED or CONTEXT REQUIRED). VERIFIED means docs exist in ~/api-docs/ or official source.
  - Fail: Any dependency with unknown status, or marked VERIFIED without actual verification.

- [ ] **16. Setup instructions for all credentials**
  - Location: PRD.md Section 9, Setup Instructions
  - Pass: Step-by-step instructions for obtaining and configuring every required credential.
  - Fail: Missing instructions, or "get an API key from the website" without specific steps.

---

## Phase 6: Specification Drafting (3 items)

- [ ] **17. Declarative acceptance criteria for every feature**
  - Location: PRD.md Section 8 (each feature)
  - Pass: Every P0 feature has predicate + when + test_level format. Machine-parsable.
  - Fail: Criteria use vague language ("works correctly"), or any P0 feature has no criteria.

- [ ] **18. NFRs with measurement methods**
  - Location: PRD.md Section 8 (per feature) or dedicated NFR section
  - Pass: Performance, reliability, security specified with concrete measurement methods.
  - Fail: NFRs say "fast" or "secure" without numbers or verification methods.

- [ ] **19. I/O examples for every feature**
  - Location: PRD.md Section 8 (each feature)
  - Pass: At least one concrete input/output example per feature, including error cases.
  - Fail: Any P0 feature missing I/O examples, or examples use placeholder data.

---

## Phase 8: Data Architecture (1 item)

- [ ] **20. Seed data provided**
  - Location: specs/data-architecture.md or PRD.md Section 10
  - Pass: Realistic sample data for development and testing. Covers all entity types.
  - Fail: No seed data, or seed data uses lorem ipsum / obvious placeholders.

---

## Phase 9: Test Specifications (2 items)

- [ ] **21. Tests at all 3 levels**
  - Location: specs/test-specifications.md
  - Pass: Unit tests (100% of acceptance criteria), integration tests (all flows), E2E tests (critical paths).
  - Fail: Any level missing, or unit test count does not match acceptance criteria count.

- [ ] **22. CI pipeline specified**
  - Location: specs/test-specifications.md (CI section)
  - Pass: PR checks and merge-to-main checks defined. Which tests must pass at each stage.
  - Fail: No CI specification, or all tests lumped together without stage differentiation.

---

## Phase 10: Sprint Planning (3 items)

- [ ] **23. Sprint phases sized 5-15 minutes each**
  - Location: tasks.md (per phase)
  - Pass: Every phase has estimated agent time between 5 and 15 minutes. Phases larger than 15 min are split.
  - Fail: Any phase exceeds 15 min, or no time estimates provided.

- [ ] **24. No dependency cycles in phase graph**
  - Location: Sprint plan dependency graph
  - Pass: Dependency graph is a DAG (directed acyclic graph). Every phase reachable from PoC.
  - Fail: Circular dependency detected, or orphan phases with no dependency chain to PoC.

- [ ] **25. Every P0 feature assigned to a phase**
  - Location: tasks.md Coverage Check table
  - Pass: Coverage matrix shows 100% of P0 features mapped to phases. Zero gaps.
  - Fail: Any P0 feature from PRD.md Section 3 not appearing in tasks.md.

---

## Scoring

| Result | Meaning | Action |
|--------|---------|--------|
| 25/25 | Complete | Proceed to delivery |
| 22-24 | Minor gaps | Fix gaps, re-audit affected items |
| 18-21 | Significant gaps | Revisit the phase(s) that produced failing items |
| <18 | Incomplete | Major rework needed -- identify which phases were rushed |

**Total: [ ] / 25**

---

*Generated by PRD Creator v2.0*
*Checklist version: 1.0.0*
