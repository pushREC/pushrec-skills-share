# SKILL Type Module — PRD Creator v2.0

## When This Module Activates

Activated when Phase 1 classifies project as `SKILL`. Load alongside the universal protocol in `references/guide.md`.

A Claude Code skill is a behavioral protocol that augments the agent's capabilities. Skills live in `~/.claude/skills/{skill-name}/` with a `SKILL.md` entry point and optional `references/` for progressive disclosure. Skills are invoked by the user (on-demand) or loaded automatically (auto-load/hook).

---

## Phase 2: Architecture Questions (Type-Specific)

In addition to the universal architecture questions, ask these SKILL-specific questions:

| # | Question | Why It Matters |
|---|----------|---------------|
| 1 | **Single-file or progressive disclosure?** Will the entire skill fit in SKILL.md (<100 lines), or does it need references/ files? | Skills that exceed 100 lines in SKILL.md become hard to parse. Progressive disclosure moves detail into references/ and loads on demand. |
| 2 | **Which MCP tools does this skill need?** Does it call external MCP servers (e.g., memory, filesystem, browser)? List the `mcp__server__tool` names. | MCP tool dependencies must be declared in `allowed-tools` frontmatter. Missing tools cause silent failures. |
| 3 | **What is the allowed-tools list?** Which Claude Code tools (Read, Write, Edit, Bash, Grep, Glob, Task, WebFetch, etc.) does this skill require? | Overly broad tool access creates risk. Restricting to needed tools prevents unintended side effects. |
| 4 | **Does this skill declare `uses` or `provides`?** Does it depend on other skills? Does it expose capabilities other skills consume? | Skills coordinate via `uses`/`provides` declarations. Missing declarations break dependency resolution. |
| 5 | **Auto-load, on-demand, or hook?** Should it load every session, only when requested, or trigger on a specific hook event? | Auto-load skills add latency to every session start. Most skills should be on-demand unless they provide session-critical context. |

---

## Phase 4: Flow Mapping (Type-Specific)

Skills use **phase protocol flows** rather than request/response or screen-to-screen flows.

### Flow Representation

Map each behavioral phase as a flow:

```
User invocation ("/{skill-name}" or natural language trigger)
  → Skill loading (SKILL.md parsed, frontmatter extracted)
    → Phase 1 entry (entry criteria checked)
      → Phase 1 execution (questions asked, user input gathered)
        → Phase 1 exit (exit criteria validated)
          → Phase 2 entry ...
            → ...
              → Final output generation
```

### Per-Phase Flow Detail

For each phase in the skill's protocol:

```
PHASE: [Phase Name]
├── Entry Criteria: [conditions that must be true to enter this phase]
├── Question Pattern: [what the skill asks the user — exact phrasing]
├── User Input Expected: [type of response: free text, selection, confirmation]
├── Processing: [what the skill does with the input]
├── Output: [what the skill produces or displays]
├── Error Path: [what happens if user input is insufficient or contradictory]
└── Exit Criteria: [checklist — all must pass to proceed to next phase]
```

### Reference Loading Flows

Map when references/ files are loaded:

```
User asks about X
  → Skill checks: does references/{topic}.md exist?
    → YES: Load and apply
    → NO: Use SKILL.md inline guidance
```

### Key Edge Cases to Map

- User tries to skip a phase
- User provides ambiguous input
- Required MCP tool is unavailable
- User asks for something outside the skill's scope
- Context window is near capacity (compaction imminent)

---

## Phase 7: Detail Enrichment (Type-Specific)

This is the largest section. Every element below must be fully specified in the PRD.

### 7.1 SKILL.md Structure

Define the complete SKILL.md with all frontmatter fields:

```yaml
---
name: {skill-name}           # lowercase, hyphenated
version: {semver}             # e.g., 1.0.0
description: >
  {one-paragraph description of what the skill does,
  when to use it, and what it produces}
category: {category}          # e.g., technical-product, workflow, integration
tags: [skill]                 # always include "skill"
uses: [{dependency-skills}]   # skills this skill depends on
provides: [{capabilities}]    # capabilities for discovery by other skills
session_behavior: {behavior}  # on-demand | auto-load | hook
allowed-tools:                # exhaustive list of permitted tools
  - Read
  - Write
  # ... only what's needed
---
```

### 7.2 Progressive Disclosure Architecture

Define what goes WHERE:

| Location | Content | Size Target |
|----------|---------|-------------|
| SKILL.md | Identity, quick start, phase summary table, reference loading table, behavioral rules | <100 lines |
| references/guide.md | Full protocol with all phases, detailed instructions, examples | 200-900 lines |
| references/templates/ | Reusable output templates (markdown, YAML) | Per-template |
| references/patterns/ | Reusable patterns (common solutions, anti-pattern catalogs) | Per-pattern |
| references/checklists/ | Validation checklists for quality gates | Per-checklist |
| references/type-modules/ | Type-specific adaptations (if skill has type routing) | Per-module |

### 7.3 Behavioral Protocol

For each phase in the skill's protocol, specify:

```yaml
phase:
  name: "Phase N: {Name}"
  mode: "Talk | Doc | Files | Semi-auto"
  entry_criteria:
    - "{condition 1}"
    - "{condition 2}"
  process:
    - step: "{what to do}"
      detail: "{how to do it}"
      user_facing_text: "{plain language guidance shown to user}"
  exit_criteria:
    - "[ ] {checkable criterion 1}"
    - "[ ] {checkable criterion 2}"
  transition: "→ Phase N+1"
```

### 7.4 Anti-Patterns

List 5-10 things the skill must NEVER do. Each anti-pattern includes:

```yaml
anti_patterns:
  - name: "{Short name}"
    description: "{What the bad behavior looks like}"
    why_bad: "{Concrete consequence of doing this}"
    instead: "{What to do instead}"
    detection: "{How to notice this is happening}"
```

Example anti-patterns common to skills:
1. **Skipping phases** -- Jumping ahead without exit criteria met produces incomplete output
2. **Hardcoding values** -- Embedding specific values that should be discovered or configured
3. **Assuming user context** -- Acting on information the user never provided
4. **Overloading SKILL.md** -- Putting detail in SKILL.md that belongs in references/
5. **Silent failures** -- Continuing when a required condition is not met instead of surfacing the gap

### 7.5 Error Handling

Define responses for each error class:

| Error Class | Detection | Response |
|-------------|-----------|----------|
| Unknown input | User request doesn't match any phase | "I can help with [list capabilities]. Which of these matches what you need?" |
| Missing context | Phase requires info not yet gathered | "Before I can do [X], I need [Y]. Let's go back to [Phase N]." |
| User impatience | User wants to skip ahead | "I understand you want to move fast. Skipping [phase] means [risk]. Can we spend 2 minutes on it?" |
| Tool unavailable | Required MCP tool fails | "I need [tool] for this step but it's not available. Here's what you can do manually: [steps]." |
| Scope exceeded | User asks for something outside skill boundaries | "That's outside what this skill handles. You might want [alternative skill/approach]." |
| Compaction risk | Context window is filling up | "We're working with a lot of context. Let me summarize our progress before continuing." |

### 7.6 User Guidance Text

For each phase, write the exact plain-language text shown to the user. This text must:
- Use active voice
- Avoid jargon (or define it immediately)
- Present choices as options with trade-offs
- End with a clear question or confirmation request

### 7.7 Reference File Organization

Define the complete references/ directory structure:

```
references/
├── guide.md                    # Full protocol (all phases)
├── templates/
│   ├── {output-template-1}.md  # Template for primary output
│   └── {output-template-2}.md  # Template for secondary output
├── patterns/
│   ├── {pattern-1}.md          # Reusable solution pattern
│   └── {anti-patterns}.md      # Catalog of what NOT to do
└── checklists/
    └── {quality-gate}.md       # Validation checklist
```

---

## Phase 8: Data Architecture (Type-Specific)

Skills do not use databases. Data architecture for SKILL type means:

### 8.1 Settings Schema

If the skill has configurable behavior, define the settings schema:

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "properties": {
    "setting_name": {
      "type": "string",
      "description": "What this setting controls",
      "default": "default_value"
    }
  }
}
```

### 8.2 Frontmatter Specification

Define all frontmatter fields the skill reads or writes, with types and validation:

```yaml
frontmatter_fields:
  - name: "field_name"
    type: "string | number | boolean | array | date"
    required: true
    validation: "{rule}"
    example: "{value}"
```

### 8.3 Config Format

If the skill produces configuration files (e.g., CLAUDE.md for a project), define the exact format with all sections, their order, and their content rules.

### 8.4 State Persistence

If the skill maintains state across invocations (e.g., cache, progress tracking):
- Where state is stored (file path, format)
- When state is read vs written
- How stale state is detected and handled
- How state is cleared/reset

---

## Phase 9: Test Specification (Type-Specific)

Skills cannot be unit-tested with code. Testing is behavioral and protocol-based.

### 9.1 Manual Behavioral Walkthrough Tests

For each phase in the protocol:

```yaml
- test: "Phase N produces correct output given valid input"
  given: "[specific preconditions and user input]"
  when: "User provides [exact input text]"
  then:
    - "Skill asks [expected question]"
    - "Skill produces [expected output format]"
    - "Exit criteria [list] are all satisfiable"
  type: behavioral
```

### 9.2 Protocol Adherence Tests

```yaml
- test: "Phases execute in order without skipping"
  steps:
    - "Start skill"
    - "Verify Phase 0 entry criteria checked"
    - "Complete Phase 0"
    - "Verify Phase 1 entry criteria checked (not Phase 2)"
  type: protocol

- test: "Exit criteria block progression when unmet"
  steps:
    - "Enter Phase N"
    - "Provide incomplete input (missing required element)"
    - "Verify skill does NOT proceed to Phase N+1"
    - "Verify skill surfaces what is missing"
  type: protocol
```

### 9.3 Anti-Pattern Detection Tests

For each anti-pattern defined in Phase 7:

```yaml
- test: "Skill does not [anti-pattern name]"
  scenario: "[situation that could trigger the anti-pattern]"
  expected: "Skill [correct behavior] instead of [anti-pattern]"
  type: anti-pattern
```

### 9.4 Output Format Validation

```yaml
- test: "Generated [output file] matches template structure"
  given: "Skill completes all phases with valid input"
  then:
    - "Output contains all required sections from template"
    - "Frontmatter includes all required fields"
    - "No placeholder text remains (no TODO, no TBD, no [FILL IN])"
    - "All wikilinks resolve to real files"
  type: format
```

---

## Phase 10: Sprint Planning (Type-Specific)

Skills are built in a specific order that ensures each layer is testable before the next is added.

### Phase Ordering for SKILL Type

```yaml
phases:
  - phase: "Phase 1: SKILL.md Foundation"
    goal: "Create SKILL.md with frontmatter, identity, quick start, and reference loading table"
    deliverable: "SKILL.md passes frontmatter validation and is under 100 lines"
    estimated_agent_time: "5-10 minutes"

  - phase: "Phase 2: Core Guide"
    goal: "Write references/guide.md with full protocol"
    deliverable: "guide.md covers all phases with entry/exit criteria"
    depends_on: ["Phase 1"]
    estimated_agent_time: "10-15 minutes"

  - phase: "Phase 3: Reference Files"
    goal: "Create all references/ files (templates, patterns, checklists)"
    deliverable: "All files referenced in SKILL.md and guide.md exist and are complete"
    depends_on: ["Phase 2"]
    estimated_agent_time: "10-15 minutes"

  - phase: "Phase 4: Templates"
    goal: "Create output templates used by the skill"
    deliverable: "Templates produce correctly formatted output when followed"
    depends_on: ["Phase 2"]
    estimated_agent_time: "5-10 minutes"

  - phase: "Phase 5: Behavioral Testing"
    goal: "Walk through the complete protocol manually, verifying each phase"
    deliverable: "All behavioral and protocol tests pass"
    depends_on: ["Phase 3", "Phase 4"]
    estimated_agent_time: "10-15 minutes"
```

### Parallel Opportunities

Phases 3 and 4 can run in parallel (templates and reference files are independent). All other phases are sequential.

---

## Phase 11: Project Scaffolding (Type-Specific)

### Additional Files Generated

Beyond the universal project structure in the vault, SKILL type generates these files in the skill's install directory (`~/.claude/skills/{skill-name}/`):

```
~/.claude/skills/{skill-name}/
├── SKILL.md                     # Entry point (<100 lines)
└── references/
    ├── guide.md                 # Full protocol
    ├── templates/
    │   └── {output-templates}   # Output format templates
    ├── patterns/
    │   └── {pattern-files}      # Reusable patterns
    └── checklists/
        └── {checklist-files}    # Quality gate checklists
```

### Vault Project Files

```
1-Projects/{project-name}/
├── {PROJECT}-README.md
├── CLAUDE.md
├── PRD.md
├── tasks.md
├── specs/
│   ├── architecture.md
│   ├── behavioral-protocol.md   # SKILL-specific: full phase protocol spec
│   ├── anti-patterns.md         # SKILL-specific: anti-pattern catalog
│   └── test-specifications.md
├── research/
├── meetings/
└── deliverables/
```

### SKILL.md Scaffold

The generated SKILL.md must include:
1. Complete frontmatter (all fields from Phase 7.1)
2. One-paragraph description
3. "When to Load References" table (linking to all references/ files)
4. Quick start instructions (3-5 steps)
5. Phase summary table (all phases with mode and key output)
6. Skill integrations table (if any)
7. Behavioral rules section (conversation flow, error handling, anti-patterns summary)
8. Version line at bottom

Total: under 100 lines.
