# CLI Type Module — PRD Creator v2.0

## When This Module Activates

Activated when Phase 1 classifies project as `CLI`. Load alongside the universal protocol in `references/guide.md`. Covers command-line tools: build tools, data processors, utilities, DevOps tools, and any program invoked from a terminal.

---

## Phase 2: Architecture Questions (Type-Specific)

Supplement the universal architecture questions with these CLI-specific questions:

1. **Language choice:** Node.js (fast dev, npm ecosystem), Python (scripting, data), Rust (performance, single binary), Go (concurrency, cross-compile)? Trade-off: Node/Python = faster dev but runtime dependency. Rust/Go = slower dev but zero-dependency binary.
2. **Package distribution:** npm (`npx tool`), pip (`pip install tool`), cargo (`cargo install tool`), Homebrew formula, standalone binary (GitHub Releases), or Docker image? What does the target audience already have installed?
3. **Config format:** TOML (Rust/Go convention), YAML (DevOps convention), JSON (universal but no comments), or INI (simple key-value)? Will users edit configs by hand?
4. **Interactive vs non-interactive:** Pure non-interactive (flags only, pipe-friendly)? Interactive prompts (inquirer/dialoguer)? Both modes (interactive when TTY detected, flags when piped)?
5. **Global install vs project-local:** System-wide tool (`tool --version`) or project-local (`npx tool`, `poetry run tool`)?

---

## Phase 4: Flow Mapping (Type-Specific)

### Command Tree

Define the complete command hierarchy:

```
tool
├── init                    # Initialize a new project
├── build                   # Build the project
│   ├── --watch             # Watch mode
│   └── --target <env>      # Target environment
├── deploy                  # Deploy to production
│   ├── --dry-run           # Preview without deploying
│   └── --force             # Skip confirmation
├── config                  # Manage configuration
│   ├── get <key>           # Get a config value
│   ├── set <key> <value>   # Set a config value
│   └── list                # List all config values
└── help                    # Show help
```

### Argument Parsing Flow

For each command, map the parsing pipeline:

```
Raw args received
├── Parse global flags (--verbose, --no-color, --config <path>)
├── Identify subcommand
├── Parse subcommand flags and positional args
├── Validate required args present → exit 1 with usage if missing
├── Validate arg types/ranges → exit 1 with specific error if invalid
├── Load config file (merge: defaults < config file < env vars < CLI flags)
├── Execute command logic
│   ├── Success → output to stdout, exit 0
│   ├── Expected error → message to stderr, exit 1
│   └── Unexpected error → message + stack to stderr, exit 2
└── Cleanup (temp files, connections)
```

### stdin/stdout/stderr Handling

Define data flow contracts:

| Stream | Used For | Format |
|--------|----------|--------|
| **stdin** | Piped input data, interactive prompts | Line-delimited text, JSON (if `--json` flag) |
| **stdout** | Primary output (results, data) | Human-readable (default), JSON (`--json`), table (`--format table`) |
| **stderr** | Errors, warnings, progress, logs | Always human-readable, prefixed with level |

Piping contract: `stdout` must be machine-parsable when `--json` flag is set. Progress indicators and informational messages go to `stderr` only so they do not corrupt piped output.

---

## Phase 7: Detail Enrichment (Type-Specific)

This is the most critical phase for CLI projects. Every help string, exit code, and output format must be specified to eliminate user confusion.

### Help Text Specification

Define exact help text for the root command and every subcommand:

**Root help (`tool --help`):**
```
tool - Short description of what the tool does

USAGE:
  tool <command> [options]

COMMANDS:
  init       Initialize a new project in the current directory
  build      Build the project for the specified target
  deploy     Deploy the built project to production
  config     Get, set, or list configuration values

GLOBAL OPTIONS:
  -v, --verbose     Enable verbose output (repeat for debug: -vv)
  -q, --quiet       Suppress all output except errors
      --no-color    Disable colored output
      --config      Path to config file (default: ./tool.config.toml)
  -h, --help        Show this help message
      --version     Show version number

EXAMPLES:
  tool init                    Create a new project
  tool build --watch           Build and watch for changes
  tool deploy --dry-run        Preview deployment without executing

Run 'tool <command> --help' for more information on a specific command.
```

**Subcommand help (`tool build --help`):**
```
tool build - Build the project for the specified target

USAGE:
  tool build [options]

OPTIONS:
  -w, --watch              Watch for changes and rebuild automatically
  -t, --target <env>       Target environment (default: development)
                           Values: development, staging, production
  -o, --output <dir>       Output directory (default: ./dist)
      --clean              Remove output directory before building
      --minify             Enable minification (default: true for production)
  -h, --help               Show this help message

EXAMPLES:
  tool build                          Build for development
  tool build --target production      Build for production
  tool build --watch --no-minify      Watch mode without minification
```

### Exit Codes

Define every exit code the tool can produce:

| Code | Meaning | When | stderr Output |
|------|---------|------|---------------|
| 0 | Success | Command completed without errors | None (or informational if `--verbose`) |
| 1 | General error | Invalid input, business logic failure, expected error | Error message describing what went wrong |
| 2 | Usage error | Missing required argument, unknown flag, invalid flag value | Error message + "Run 'tool --help' for usage" |
| 3 | Config error | Config file not found, invalid format, missing required key | Error with config file path and specific issue |
| 4 | Network error | Connection failed, timeout, DNS resolution failure | Error with URL and suggestion to check network |
| 5 | Permission error | File not writable, directory not accessible, auth failed | Error with path/resource and required permissions |
| 130 | Interrupted | User pressed Ctrl+C | None (clean shutdown) |

### Output Formats

Specify every output format the tool supports:

**Human-readable (default):**
```
Building project...
  ✓ Compiled 42 files (1.2s)
  ✓ Generated types (0.3s)
  ✓ Copied assets (0.1s)

Build complete in 1.6s
Output: ./dist/
```

**JSON (`--json` or `--format json`):**
```json
{
  "status": "success",
  "filesCompiled": 42,
  "duration": {
    "compile": 1200,
    "types": 300,
    "assets": 100,
    "total": 1600
  },
  "outputDir": "./dist/"
}
```

**Table (`--format table`):**
```
STEP         FILES    DURATION
Compiled     42       1.2s
Types        -        0.3s
Assets       8        0.1s
─────────────────────────────
Total                 1.6s
```

**Quiet (`--quiet`):**
No output on success. Only errors to stderr on failure. Exit code communicates result.

### Shell Completion

Specify completion behavior for each shell:

```yaml
shells:
  bash:
    install: 'tool completion bash > /etc/bash_completion.d/tool'
    features: [commands, flags, flag-values, file-paths]
  zsh:
    install: 'tool completion zsh > "${fpath[1]}/_tool"'
    features: [commands, flags, flag-values, file-paths, descriptions]
  fish:
    install: 'tool completion fish > ~/.config/fish/completions/tool.fish'
    features: [commands, flags, flag-values, file-paths, descriptions]

completable_values:
  --target: ["development", "staging", "production"]
  --format: ["json", "table", "plain"]
  --config: "<file-path>"  # complete file paths
```

### Config File Specification

Define the config file format, location, defaults, and override precedence:

**Config file (`tool.config.toml`):**
```toml
# tool configuration file
# Generated by: tool init

[build]
target = "development"        # development | staging | production
output = "./dist"             # output directory
minify = false                # enable minification
source_maps = true            # generate source maps

[deploy]
provider = "vercel"           # deployment provider
region = "iad1"               # deployment region
confirm = true                # require confirmation before deploying

[output]
color = true                  # colored terminal output
format = "human"              # human | json | table
```

**Override precedence (lowest to highest):**
1. Built-in defaults (hardcoded)
2. Config file (`./tool.config.toml`, then `~/.config/tool/config.toml`)
3. Environment variables (`TOOL_BUILD_TARGET=production`)
4. CLI flags (`--target production`)

Environment variable naming: `TOOL_` prefix + section + `_` + key, all uppercase. Nested: `TOOL_BUILD_TARGET`, `TOOL_DEPLOY_PROVIDER`.

### Progress Indicators

Define when to show progress and what kind:

| Operation Duration | Indicator | Behavior |
|-------------------|-----------|----------|
| < 1 second | None | Instant feedback via result |
| 1-10 seconds | Spinner | Animated spinner with status text, updates to stderr |
| > 10 seconds | Progress bar | `[████████░░░░] 67% (42/63 files)` to stderr |
| Indeterminate | Spinner | Spinner with elapsed time counter |

Spinner must stop cleanly on Ctrl+C. Progress indicators write to stderr only (never stdout).

### Color Output

Define color usage conventions:

| Element | Color | When |
|---------|-------|------|
| Success messages | Green | Checkmarks, completion messages |
| Error messages | Red | All error output |
| Warning messages | Yellow | Non-fatal issues, deprecation notices |
| Info/emphasis | Cyan/Bold | Filenames, counts, durations |
| Dim text | Gray | Secondary information, timestamps |

Color is disabled when: `--no-color` flag is set, `NO_COLOR` env var is set (any value), `TERM=dumb`, stdout is not a TTY (piped). Use `FORCE_COLOR=1` to override detection.

---

## Phase 8: Data Architecture (Type-Specific)

### Config File Schema

Define the schema for the config file as TypeScript types (for documentation) and validation:

```typescript
interface ToolConfig {
  build: {
    target: "development" | "staging" | "production";  // default: "development"
    output: string;                                      // default: "./dist"
    minify: boolean;                                     // default: false
    sourceMaps: boolean;                                 // default: true
  };
  deploy: {
    provider: "vercel" | "aws" | "gcp";                 // default: "vercel"
    region: string;                                      // default: "iad1"
    confirm: boolean;                                    // default: true
  };
  output: {
    color: boolean;                                      // default: true (if TTY)
    format: "human" | "json" | "table";                  // default: "human"
  };
}
```

### Input/Output Type Definitions

Define the shape of data that flows through stdin and stdout:

```typescript
// stdin input (when piped)
type StdinInput = string; // line-delimited, one item per line

// stdout output (JSON mode)
interface CommandResult {
  status: "success" | "error";
  command: string;
  duration: number;        // milliseconds
  data: Record<string, unknown>; // command-specific payload
  warnings?: string[];
}

// stderr output (errors)
interface ErrorOutput {
  code: number;            // exit code
  message: string;         // human-readable error
  suggestion?: string;     // "Did you mean...?" or "Try running..."
}
```

### State File Format (if persistent state needed)

```typescript
// .tool/state.json (managed by tool, not user-edited)
interface ToolState {
  version: string;           // tool version that last wrote this file
  lastBuild: string | null;  // ISO 8601 timestamp
  lastDeploy: string | null; // ISO 8601 timestamp
  cache: Record<string, { hash: string; builtAt: string }>;
}
```

---

## Phase 9: Test Specification (Type-Specific)

### Shell Invocation Tests

Test the CLI by invoking it as a subprocess and asserting on stdout, stderr, and exit code:

```typescript
import { execSync, ExecSyncOptionsWithStringEncoding } from "child_process";
import { describe, it, expect } from "vitest";

const run = (args: string, options?: Partial<ExecSyncOptionsWithStringEncoding>) => {
  try {
    const stdout = execSync(`node ./bin/tool.js ${args}`, {
      encoding: "utf-8",
      timeout: 10000,
      ...options,
    });
    return { stdout: stdout.trim(), stderr: "", exitCode: 0 };
  } catch (error: any) {
    return {
      stdout: error.stdout?.trim() ?? "",
      stderr: error.stderr?.trim() ?? "",
      exitCode: error.status,
    };
  }
};

describe("tool build", () => {
  it("exits 0 on successful build", () => {
    const result = run("build --target development");
    expect(result.exitCode).toBe(0);
    expect(result.stdout).toContain("Build complete");
  });

  it("exits 2 for unknown flag", () => {
    const result = run("build --nonexistent");
    expect(result.exitCode).toBe(2);
    expect(result.stderr).toContain("Unknown option");
  });

  it("outputs valid JSON with --json flag", () => {
    const result = run("build --json");
    expect(result.exitCode).toBe(0);
    const parsed = JSON.parse(result.stdout);
    expect(parsed.status).toBe("success");
    expect(parsed.duration).toBeGreaterThan(0);
  });
});
```

### Flag Combination Matrix

Test that flags interact correctly:

```typescript
describe("flag combinations", () => {
  it("--quiet suppresses stdout", () => {
    const result = run("build --quiet");
    expect(result.stdout).toBe("");
    expect(result.exitCode).toBe(0);
  });

  it("--quiet + --json outputs JSON only", () => {
    const result = run("build --quiet --json");
    // --json takes precedence over --quiet for stdout
    const parsed = JSON.parse(result.stdout);
    expect(parsed.status).toBe("success");
  });

  it("--verbose increases output detail", () => {
    const normal = run("build");
    const verbose = run("build --verbose");
    expect(verbose.stderr.length).toBeGreaterThan(normal.stderr.length);
  });

  it("--no-color strips ANSI codes", () => {
    const result = run("build --no-color");
    expect(result.stdout).not.toMatch(/\x1B\[/);
  });
});
```

### Help Text Verification

```typescript
describe("help text", () => {
  it("--help shows usage information", () => {
    const result = run("--help");
    expect(result.exitCode).toBe(0);
    expect(result.stdout).toContain("USAGE:");
    expect(result.stdout).toContain("COMMANDS:");
    expect(result.stdout).toContain("GLOBAL OPTIONS:");
  });

  it("subcommand --help shows subcommand usage", () => {
    const result = run("build --help");
    expect(result.exitCode).toBe(0);
    expect(result.stdout).toContain("tool build");
    expect(result.stdout).toContain("OPTIONS:");
  });

  it("unknown command suggests similar commands", () => {
    const result = run("buidl");
    expect(result.exitCode).toBe(2);
    expect(result.stderr).toContain("Did you mean 'build'?");
  });
});
```

### Pipe/Redirect Tests

```typescript
describe("piping and redirection", () => {
  it("accepts stdin input", () => {
    const result = run("process", { input: "line1\nline2\nline3\n" });
    expect(result.exitCode).toBe(0);
  });

  it("stdout is pipeable (no TTY decorations)", () => {
    // When stdout is not a TTY, output must be clean (no spinners, no color)
    const result = run("build --json");
    const parsed = JSON.parse(result.stdout);
    expect(parsed).toBeDefined();
  });
});
```

---

## Phase 10: Sprint Planning (Type-Specific)

### Phase Ordering for CLI Projects

```
Phase 1: Core Parsing (command tree, arg parsing, config loading)
Phase 2: Base Commands (primary functionality, happy path)
Phase 3: Advanced Commands (secondary commands, complex operations)
Phase 4: Output Formatting (human-readable, JSON, table, quiet, color)
Phase 5: Config System (config file, env vars, override precedence)
Phase 6: Shell Completion + Help Refinement + Error Suggestions
```

### Parallel Opportunities

Independent commands can be built in parallel once the parsing framework exists:

```yaml
waves:
  - name: "Wave 1: Foundation"
    agents: 1
    phases: [arg-parsing, config-loading, output-framework]
  - name: "Wave 2: Commands (parallel)"
    agents: 3
    phases: [init-command, build-command, deploy-command]
    file_ownership:
      agent-1: { owns: ["src/commands/init/"], readonly: ["src/cli/", "src/config/"] }
      agent-2: { owns: ["src/commands/build/"], readonly: ["src/cli/", "src/config/"] }
      agent-3: { owns: ["src/commands/deploy/"], readonly: ["src/cli/", "src/config/"] }
  - name: "Wave 3: Polish"
    agents: 1
    phases: [output-formatting, config-command, shell-completion, error-suggestions]
  - name: "Wave 4: Testing"
    agents: 1
    phases: [flag-matrix-tests, pipe-tests, help-text-tests, integration-tests]
```

### CLI-Specific Phase Sizing

- Arg parsing framework: 5-10 min
- Config system (load, merge, validate): 10-15 min
- Base command implementation (per command): 10-15 min
- Output formatting (all formats): 10-15 min
- Shell completion generation: 5-10 min
- Help text refinement: 5 min
- Flag combination test matrix: 10-15 min

---

## Phase 11: Project Scaffolding (Type-Specific)

### Additional Files for CLI Projects

**`specs/command-reference.md`** — Contains:
- Complete command tree with all subcommands
- Every command with: usage line, description, options table, examples
- Global options section
- Exit code reference table
- Environment variable reference table
- Piping and redirection behavior

Example structure:
```markdown
## tool build

Build the project for the specified target.

**Usage:** `tool build [options]`

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| --watch | -w | boolean | false | Watch for changes |
| --target | -t | string | development | Target environment |
| --output | -o | string | ./dist | Output directory |

**Examples:**
tool build
tool build --target production --minify
tool build --watch --no-minify
```

**`specs/config-schema.md`** — Contains:
- Config file format and location (primary, fallback)
- Every config key with type, default, description, validation rules
- Override precedence diagram (defaults < config < env < flags)
- Environment variable naming convention
- Example config file with all options documented
- Migration notes for config format changes between versions

---

*Type module version: 2.0.0*
*Applies to: Build tools, data processors, utilities, DevOps tools, code generators, any terminal-invoked program*
