# Cross-Reference Consistency Audit

Run after the completeness audit. Verifies that all generated files agree with each other. Inconsistencies between files cause implementation bugs that are hard to diagnose.

---

## 1. Entity Name Consistency

Check that entity names are identical across all files. A single entity must use the same name everywhere -- no synonyms, no abbreviations, no pluralization differences.

- [ ] **1a. PRD.md Section 7 entity names match specs/data-architecture.md table/collection names**
  - How: List all entity names from PRD Section 7. List all table/type names from data architecture. Compare.
  - Pass: 1:1 mapping with identical naming (including casing).
  - Fail: "User" in PRD but "users" in schema, "OrderItem" in PRD but "order_item" in schema without documented naming convention.

- [ ] **1b. PRD.md entity names match specs/test-specifications.md test subjects**
  - How: Every entity from PRD should appear in at least one unit test or integration test.
  - Pass: All entities represented in test specs.
  - Fail: Entity defined in PRD but no tests reference it.

- [ ] **1c. PRD.md entity names match tasks.md task descriptions**
  - How: Tasks referencing entities must use the PRD entity name.
  - Pass: Consistent naming throughout.
  - Fail: Task says "create order system" but PRD entity is "Purchase".

- [ ] **1d. Glossary terms used consistently in all files**
  - How: Every term in PRD.md Glossary should be used verbatim wherever that concept appears.
  - Pass: No synonyms used for glossary terms in any file.
  - Fail: Glossary defines "Subscription" but some files use "Membership" for the same concept.

---

## 2. Technology Version Consistency

Check that technology versions match across all files. A version mismatch causes "works on my machine" failures.

- [ ] **2a. PRD.md Section 6 versions match CLAUDE.md technology stack table**
  - How: Compare version columns in both files.
  - Pass: Identical versions.
  - Fail: PRD says "Next.js 15.x" but CLAUDE.md says "Next.js 14.x".

- [ ] **2b. PRD.md versions match specs/test-specifications.md CI configuration**
  - How: If test specs reference runtime versions (Node, Python), they must match PRD.
  - Pass: All runtime and framework versions consistent.
  - Fail: Tests assume Node 18 but PRD specifies Node 20.

- [ ] **2c. PRD.md versions match specs/data-architecture.md library versions**
  - How: If data architecture references ORM versions, database drivers, or validators, they must match PRD.
  - Pass: Library versions consistent.
  - Fail: Schema uses Convex v1 syntax but PRD specifies Convex v2.

---

## 3. Acceptance Criteria to Test Spec Mapping

Every acceptance criterion in the PRD must have a corresponding test. Every test must trace back to a criterion.

- [ ] **3a. Every PRD acceptance predicate has a matching test in test specs**
  - How: Extract all `predicate:` values from PRD Section 8. Find each in test specs (by `prd_ref` field).
  - Pass: 1:1 mapping -- every predicate has a test.
  - Fail: Predicate "response.status == 201 when valid email" has no test.

- [ ] **3b. Every test in test specs references a valid PRD section**
  - How: Check `prd_ref` field in each test. Verify the referenced section exists in PRD.
  - Pass: All references valid.
  - Fail: Test references "Section 8, Feature: Notifications" but PRD has no such feature.

- [ ] **3c. Test levels match acceptance criteria test_level tags**
  - How: If PRD says `test_level: unit`, the corresponding test must be in `unit_tests` section.
  - Pass: All test levels match.
  - Fail: PRD marks criterion as `unit` but the only matching test is in `e2e_tests`.

---

## 4. Task List to P0 Feature Coverage

The task list must implement every P0 feature. No feature left behind.

- [ ] **4a. Every P0 feature from PRD Section 3 appears in tasks.md Coverage Check table**
  - How: List P0 features from PRD. Compare against tasks.md Coverage Check.
  - Pass: 100% coverage -- every P0 feature has at least one phase assignment.
  - Fail: P0 feature "User Authentication" not in coverage table.

- [ ] **4b. Every task in tasks.md references a valid PRD acceptance predicate**
  - How: Each task has `acceptance: [predicate]`. Verify predicate exists in PRD Section 8.
  - Pass: All task predicates trace to PRD.
  - Fail: Task acceptance says "search returns results" but PRD predicate is "response.results.length > 0".

- [ ] **4c. Phase dependencies in tasks.md match sprint plan dependency graph**
  - How: Compare "depends on" fields in tasks.md with the Mermaid dependency graph.
  - Pass: Identical dependency structure.
  - Fail: tasks.md says Phase 3 depends on Phase 1, but graph shows Phase 3 depends on Phase 2.

---

## 5. Scope Boundary Consistency

OUT-of-scope items must not appear as features, tasks, or tests anywhere.

- [ ] **5a. No OUT items appear as P0 features**
  - How: List all items from PRD Section 3 OUT. Search PRD Section 8 for any matching features.
  - Pass: Zero overlap.
  - Fail: "Mobile app" is OUT but a feature spec describes mobile-specific behavior.

- [ ] **5b. No OUT items appear as tasks**
  - How: Search tasks.md for any reference to OUT-scope items.
  - Pass: Zero overlap.
  - Fail: Task says "add mobile responsive layout" but "Mobile optimization" is OUT.

- [ ] **5c. Phase MUST NOT lists do not conflict with phase Scope IN lists**
  - How: For each phase, verify no item appears in both Scope IN and Scope OUT / MUST NOT.
  - Pass: Zero conflicts.
  - Fail: Phase 2 Scope IN says "implement auth" but Phase 2 MUST NOT says "no auth work."

---

## 6. File Structure Consistency

Generated project structure must match what CLAUDE.md and PRD.md reference.

- [ ] **6a. Every file referenced in CLAUDE.md File Registry exists**
  - How: List all file paths from CLAUDE.md. Verify each file exists in the project.
  - Pass: All referenced files exist.
  - Fail: CLAUDE.md references "specs/api-dependencies.md" but file was not created.

- [ ] **6b. Wikilinks in all files resolve to existing files**
  - How: Extract all `[[wikilinks]]` from generated files. Verify each target exists.
  - Pass: All wikilinks resolve.
  - Fail: `[[specs/architecture]]` link but file is named `specs/architecture.md` (check format).

---

## Resolution Protocol

When an inconsistency is found:

1. **Identify the source of truth.** PRD.md is primary. If PRD conflicts with other files, other files are wrong.
2. **Fix the dependent file.** Update test specs, tasks, CLAUDE.md, or data architecture to match PRD.
3. **If PRD itself is wrong**, update PRD first (add to Decision Log), then propagate changes.
4. **Re-audit affected items** after fixing.

---

**Consistency Score: [ ] / 18 items**

---

*Generated by PRD Creator v2.0*
*Checklist version: 1.0.0*
