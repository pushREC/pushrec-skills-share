# [Project Name] -- Agent Instructions

## Pre-Flight Protocol

Before starting ANY work, read these files in order:

1. This CLAUDE.md (you are reading it)
2. PRD.md -- complete requirements, acceptance criteria, entity model
3. tasks.md -- your current phase assignment, scope boundaries
4. specs/architecture.md -- key decisions, rationale, constraints

Do NOT begin implementation until you have read all four files.

---

## Technology Stack

| Component | Technology | Version | Setup Command |
|-----------|-----------|---------|--------------|
| [e.g., Runtime] | [e.g., Node.js] | [e.g., 20 LTS] | [e.g., `nvm use 20`] |
| [e.g., Framework] | [e.g., Next.js] | [e.g., 15.x] | [e.g., `npx create-next-app@latest`] |
| [e.g., Database] | [e.g., Convex] | [e.g., latest] | [e.g., `npx convex dev`] |
| [e.g., Testing] | [e.g., Vitest] | [e.g., 2.x] | [e.g., `npx vitest`] |
| [e.g., Linter] | [e.g., ESLint] | [e.g., 9.x] | [e.g., `npx eslint .`] |

---

## File Registry

| Tier | Files | Purpose | When to Read |
|------|-------|---------|-------------|
| 1 (Core) | PRD.md, CLAUDE.md, tasks.md | Requirements, instructions, phase plan | Before every session |
| 2 (Specs) | specs/architecture.md, specs/data-architecture.md, specs/test-specifications.md, specs/api-dependencies.md | Detailed specifications | When working on related phase |
| 3 (Reference) | research/*.md | Background research, API docs, competitor analysis | When investigating unknowns |

### File Ownership

[For parallel agent execution -- define which agent owns which files]

| Agent | Owns (read-write) | Shared (read-only) |
|-------|-------------------|-------------------|
| [agent-1] | [paths] | [paths] |
| [agent-2] | [paths] | [paths] |

---

## Boundaries

### Always Do

- Run tests before marking any phase complete
- Check acceptance criteria against PRD.md for every feature
- Mark `CONTEXT REQUIRED` for anything uncertain -- never guess
- Verify output matches the input/output examples in PRD.md
- Write tests BEFORE or alongside implementation, never after
- Use exact entity names, field names, and types from PRD.md
- [type-specific: e.g., "Run `npx convex deploy --yes` after schema changes"]
- [type-specific: e.g., "Use semantic HTML elements for accessibility"]

### Ask First

- Modifying schema after Phase 1 data foundation is complete
- Adding dependencies not listed in PRD.md Section 9
- Changing scope boundaries (P0/P1/OUT classifications)
- Renaming entities or attributes defined in PRD.md Section 7
- [type-specific: e.g., "Adding new API endpoints not in spec"]
- [type-specific: e.g., "Changing routing structure"]

### Never Do

- Implement features not in the current phase scope (check tasks.md phase non-goals)
- Modify files owned by another agent (check File Ownership table above)
- Skip test specifications from specs/test-specifications.md
- Fabricate API endpoints -- verify against specs/api-dependencies.md
- Use vague error messages ("something went wrong") -- use specific messages
- Commit code that does not type-check or lint
- [type-specific: e.g., "Use inline styles instead of Tailwind classes"]
- [type-specific: e.g., "Use `var` instead of `const`/`let`"]

---

## Phase Verification Checklist

Before marking ANY phase complete, verify all of the following:

- [ ] All tasks in tasks.md for this phase are checked off
- [ ] Every acceptance criteria from PRD.md for features in this phase passes
- [ ] Tests from specs/test-specifications.md for this phase are written and passing
- [ ] No scope creep occurred (compare implementation against phase non-goals in tasks.md)
- [ ] No new dependencies were added without approval
- [ ] All files follow the project's naming and structure conventions
- [ ] Code type-checks (`[type-check command]`)
- [ ] Code lints cleanly (`[lint command]`)

---

## Error Recovery Protocol

When you encounter an issue during implementation:

1. **Check PRD.md** -- the answer may be in the feature specification or acceptance criteria
2. **Check specs/** -- detailed requirements may resolve the ambiguity
3. **Check api-dependencies.md** -- external API behavior may be documented
4. **If not specified anywhere:** mark as `CONTEXT REQUIRED` in a code comment and in tasks.md, then move to the next unblocked task
5. **If blocked entirely:** document the blocker in tasks.md under the current phase, describe what information is needed, and stop

Never guess. Never assume. Never fabricate.

---

## External API Safety

- Every API call must reference a verified endpoint from specs/api-dependencies.md
- Every API response must be validated against the documented response shape
- Every error code must be handled according to the documented error taxonomy
- If an endpoint is marked `CONTEXT REQUIRED`, do NOT call it -- skip and document

---

## Commit and PR Guidelines

- Commit messages reference the phase: `Phase N: [description]`
- One PR per phase (or per wave for parallel execution)
- PR description links to the PRD section and lists acceptance criteria verified
- Do not merge without passing CI (unit + integration + lint + type-check)

---

*Generated by PRD Creator v2.0*
*Template version: 1.0.0*
