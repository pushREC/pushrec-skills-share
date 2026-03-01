---
name: prd-creator
version: 2.0.0
description: >
  Universal PRD engine: 12-phase first-principles protocol with dynamic type routing.
  Works for ANY project type (web, API, CLI, skill, automation, voice, data, bot, plugin, lib, MCP, mobile, extension).
  Produces executable specifications, project scaffolding, sprint plans, and test specs.
  Aliases: /prd, /spec, /requirements.
category: technical-product
tags: [skill]
uses: [api-docs-finder, cognitive-excellence, vault-manager, first-principles, debate-orchestrator]
provides: [prd-creation, project-scaffolding, sprint-planning, test-specification]
session_behavior: on-demand
allowed-tools:
  - Read
  - Write
  - Edit
  - Grep
  - Glob
  - Bash
  - Task
  - AskUserQuestion
---

# PRD Creator v2.0 — The Foundation Engine

A universal specification engine that transforms plain-language descriptions into executable project foundations through 12-phase first-principles discovery. Adapts to ANY project type via dynamic routing.

## When to Load References

| Need | Load |
|------|------|
| Full 12-phase protocol | [references/guide.md](references/guide.md) |
| Type-specific detail | [references/type-modules/{type}.md](references/type-modules/) |
| PRD template | [references/templates/prd-template.md](references/templates/prd-template.md) |
| Project CLAUDE.md template | [references/templates/claude-md-template.md](references/templates/claude-md-template.md) |
| Tasks template | [references/templates/tasks-template.md](references/templates/tasks-template.md) |
| Test spec template | [references/templates/test-spec-template.yaml](references/templates/test-spec-template.yaml) |
| Sprint plan template | [references/templates/sprint-plan-template.md](references/templates/sprint-plan-template.md) |
| Quality checklists | [references/checklists/](references/checklists/) |
| Reusable patterns | [references/patterns/](references/patterns/) |

## Quick Start

1. Load `references/guide.md` — follow the 12-phase protocol
2. Phase 1 classifies project type → load matching `references/type-modules/{type}.md`
3. Use templates from `references/templates/` during Phases 6-11
4. Run checklists from `references/checklists/` in Phase 12

## 12-Phase Protocol (Summary)

| Phase | Name | Mode | Key Output |
|-------|------|------|-----------|
| 0 | First Principles Decomposition | Talk | Problem statement, assumptions surfaced |
| 1 | Problem Space + Classification | Talk | Personas, constraints, scope, **project type** |
| 2 | Solution Space Exploration | Talk | Architecture decisions, tech stack, trade-offs |
| 3 | Information Architecture | Talk | Entities, states, relationships, data flow |
| 4 | Flow Mapping | Talk | All flows (type-adapted), error paths, edge cases |
| 5 | External Dependency Audit | Semi-auto | API docs harvested, dependencies verified |
| 6 | Specification Drafting | Doc | Draft PRD, declarative acceptance criteria, NFRs |
| 7 | Detail Enrichment | Doc | Type-specific detail (zero ambiguity) |
| 8 | Data Architecture | Doc | Schema/data structures (type-adapted) |
| 9 | Test Specification | Doc | Tests at 3 levels (unit, integration, E2E) |
| 10 | Sprint Planning | Doc | PoC + MVP phases + dependency graph + wave plan |
| 11 | Project Scaffolding | Files | CLAUDE.md, tasks.md, specs/, vault structure |
| 12 | Final Assembly | Doc+Files | 25-point audit, consistency check, feedback loop |

## Project Types (Dynamic Routing)

`WEB` `API` `CLI` `SKILL` `MCP` `AUTO` `EXT` `VOICE` `DATA` `BOT` `PLUGIN` `LIB` `MOBILE`

Multi-type supported (e.g., WEB + API). Classification happens in Phase 1, confirmed by user.

## Skill Integrations

| Phase | Skill | Condition |
|-------|-------|-----------|
| 0 | `first-principles` | Always |
| 2 | `debate-orchestrator` | Complexity score >= 4 |
| 5 | `api-docs-finder` | External APIs detected |
| 6, 12 | `cognitive-excellence` | Always |
| 8 | `convex` | If Convex project |
| 9 | `playwright-cli` | If WEB/EXT type |
| 11 | `vault-manager` | Always |

---

*Version: 2.0.0 | Replaces: v1.0.0*
*Architecture: Universal first-principles core + dynamic type modules*
