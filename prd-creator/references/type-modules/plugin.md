# PLUGIN Type Module — Plugin/Extension Projects

**Type ID:** `PLUGIN`
**Activates when:** Project extends a host application (Obsidian, VS Code, WordPress, Figma, Shopify, etc.)
**Examples:** Obsidian plugin, VS Code extension, WordPress plugin, Figma plugin, Shopify app

---

## Key Concerns

| Concern | Why It Matters |
|---------|---------------|
| Host API | What the host application provides (APIs, hooks, events) |
| Lifecycle | Activation, deactivation, update, uninstall events |
| Settings | Integration with host settings UI or custom settings |
| Commands | User-facing operations registered with host |
| UI integration | Sidebars, panels, status bars, menus, modals |
| Data persistence | Host storage API vs custom storage |
| Compatibility | Host version ranges, breaking API changes |
| Distribution | Marketplace/store submission requirements |
| Security | Sandboxing, permission model, data access |
| Inter-plugin | Communication with other plugins (if applicable) |

---

## Phase 2 Additions: Architecture Questions

- **Which host application?** Obsidian, VS Code, WordPress, Figma, Shopify, other?
- **Host API version?** Which minimum host version to support?
- **Settings model?** Host-native settings UI or custom settings page?
- **Data storage?** Host storage API or custom (file, database)?
- **UI surface area?** Which host UI elements to use (sidebar, panel, status bar, command palette)?
- **Offline capability?** Does the plugin work without internet?
- **Update strategy?** Auto-update from marketplace? Manual distribution?
- **Other plugin dependencies?** Does this plugin depend on or interact with other plugins?

---

## Phase 4 Additions: Flow Mapping

### Flow Representation

Plugins use Host Event → Handler → State Change flows:

```
[Host Event / User Command / Timer]
  → Plugin Handler (registered callback)
    → Business Logic (processing, validation)
      → State Change (host state, plugin state, UI update)
        → Side Effects (file I/O, API calls, notifications)
```

### Flow Documentation

```yaml
flow: "[name]"
trigger:
  type: "command | event | lifecycle | timer | setting_change"
  host_event: "[specific host event name]"
handler:
  input: "[data provided by host]"
  processing: "[what the handler does]"
  output: "[state changes, UI updates, side effects]"
error_handling:
  - "[host API error → notify user via host notification system]"
  - "[permission denied → guide user to enable setting]"
  - "[incompatible host version → show version requirement message]"
```

### Host-Specific Flow Patterns

**Obsidian:**
```yaml
- event: "onload" → initialize plugin, register commands, add ribbon icon
- event: "onunload" → cleanup timers, save state, remove UI elements
- command: registered via app.addCommand() → execute action
- event: "file-open" → process file metadata, update sidebar
- event: "editor-change" → process content change (debounced)
```

**VS Code:**
```yaml
- event: "activate" → register providers, commands, views
- event: "deactivate" → dispose resources, save state
- command: registered via vscode.commands.registerCommand
- event: "onDidChangeTextDocument" → process document change
- provider: CompletionItemProvider, HoverProvider, TreeDataProvider
```

**WordPress:**
```yaml
- hook: "init" → register post types, taxonomies, endpoints
- hook: "admin_menu" → add settings pages
- filter: "the_content" → modify post content
- action: "save_post" → process post save
- shortcode: registered via add_shortcode() → render output
```

---

## Phase 7 Additions: Detail Enrichment

### Host API Surface

Document every host API used:
```yaml
host_apis:
  - api: "[API name]"
    version_added: "[host version]"
    usage: "[what we use it for]"
    parameters: "[input types]"
    returns: "[output types]"
    async: true|false
    deprecated: false
    alternatives: "[newer API if this is being phased out]"
```

### Settings Schema

```yaml
settings:
  - key: "[setting_key]"
    type: "string | number | boolean | enum | object"
    default: "[default value]"
    label: "[user-facing label]"
    description: "[help text]"
    validation: "[constraints]"
    requires_restart: false
    section: "[settings group/category]"
```

### Command Registration

```yaml
commands:
  - id: "[command.id]"
    title: "[User-Facing Title]"
    description: "[what it does]"
    keybinding: "[default shortcut, if any]"
    when: "[context condition for availability]"
    icon: "[icon name]"
    category: "[command category]"
```

### UI Integration Points

```yaml
ui_elements:
  - type: "sidebar | panel | status_bar | ribbon | menu | modal | notification"
    host_api: "[registration API]"
    content: "[what it displays]"
    interactions: "[clickable elements, inputs]"
    states: "[loading, active, empty, error]"
    position: "[where in the host UI]"
    responsive: "[how it adapts to host layout changes]"
```

### Compatibility Matrix

| Host Version | Plugin Version | Status | Notes |
|-------------|---------------|--------|-------|
| >= X.Y.Z | v1.0.0+ | Supported | Full functionality |
| X.Y.Z - X.Y.W | v1.0.0+ | Partial | Feature Z unavailable |
| < X.Y.Z | — | Unsupported | Won't activate |

### Lifecycle Hooks

```yaml
lifecycle:
  activate:
    runs_when: "[first install, host startup, plugin enabled]"
    actions: "[register commands, load state, create UI elements]"
    timeout: "[max allowed time]"
  deactivate:
    runs_when: "[host shutdown, plugin disabled]"
    actions: "[save state, cleanup timers, dispose UI]"
    must_complete: "[critical cleanup that must finish]"
  update:
    runs_when: "[new version installed]"
    actions: "[migrate settings, update cached data]"
    migration: "[version-specific migration logic]"
  uninstall:
    runs_when: "[user removes plugin]"
    actions: "[cleanup all data, remove settings]"
    preserves: "[data user might want to keep]"
```

---

## Phase 8 Additions: Data Architecture

### Settings Storage

```typescript
// Obsidian example
interface PluginSettings {
  featureEnabled: boolean;
  apiKey: string;
  refreshInterval: number;
  theme: "light" | "dark" | "auto";
}

const DEFAULT_SETTINGS: PluginSettings = {
  featureEnabled: true,
  apiKey: "",
  refreshInterval: 300,
  theme: "auto",
};
```

### Persistent State

```yaml
state_storage:
  method: "[host API | local file | IndexedDB]"
  schema:
    - key: "[state key]"
      type: "[type]"
      persistence: "session | permanent"
      sync: "local | cloud"
  migration:
    strategy: "[version check on load → migrate if needed]"
```

### Cache Strategy

```yaml
cache:
  storage: "[memory | host storage | file]"
  invalidation: "[TTL | event-based | manual]"
  max_size: "[bytes or entries]"
  eviction: "[LRU | FIFO | priority]"
```

---

## Phase 9 Additions: Test Specification

### Lifecycle Tests

```yaml
- test: "Plugin activates without errors"
  type: unit
  setup: { host: "obsidian", version: "1.5+" }
  steps:
    - action: "trigger plugin activate event"
      expected: "onload() completes without throwing"
    - action: "verify commands registered"
      expected: "all declared commands present in app.commands"
    - action: "verify UI elements created"
      expected: "ribbon icons, status bar items, sidebar views all present"
  verify: "no console errors, plugin state === active"

- test: "Plugin deactivates cleanly and releases all resources"
  type: unit
  setup: { host: "obsidian", plugin_state: "active_with_timers_and_ui" }
  steps:
    - action: "trigger plugin deactivate event"
      expected: "onunload() completes without throwing"
    - action: "check for lingering timers"
      expected: "all setInterval/setTimeout handles cleared"
    - action: "check for lingering event listeners"
      expected: "all registered event handlers removed"
    - action: "check for lingering UI elements"
      expected: "ribbon icons, status bar items, sidebar views removed"
  verify: "no orphaned resources, memory stable after GC"

- test: "Plugin handles activation failure gracefully"
  type: unit
  setup: { host: "obsidian", version: "1.5+", corrupt_settings: true }
  steps:
    - action: "trigger plugin activate with corrupted settings file"
      expected: "plugin falls back to DEFAULT_SETTINGS"
    - action: "verify plugin reaches active state"
      expected: "core functionality available despite settings reset"
  verify: "user notified of settings reset, no crash"
```

### Command Execution Tests

```yaml
- test: "All registered commands execute and produce expected output"
  type: integration
  setup: { host: "obsidian", plugin: "active", test_vault: "populated" }
  steps:
    - action: "invoke each command via app.commands.executeCommandById()"
      expected: "command handler runs without throwing"
    - action: "verify command output"
      expected: "expected side effect occurs (file created, modal shown, state changed)"
  verify: "every command in manifest has a working handler"

- test: "Command with missing preconditions shows user-friendly error"
  type: unit
  setup: { host: "obsidian", active_file: null }
  steps:
    - action: "invoke command that requires an active file"
      expected: "Notice shown: 'Please open a file first'"
    - action: "verify no state mutation"
      expected: "plugin state unchanged"
  verify: "no unhandled exception, user informed of required action"

- test: "Command palette entries display correct titles and icons"
  type: unit
  setup: { host: "obsidian", plugin: "active" }
  steps:
    - action: "list all plugin commands via app.commands"
      expected: "each command has title, id, and optional icon"
    - action: "verify no duplicate command IDs"
      expected: "all command IDs unique within plugin namespace"
  verify: "command palette renders all entries correctly"
```

### Settings Persistence Tests

```yaml
- test: "Settings save and reload across plugin restarts"
  type: integration
  setup: { host: "obsidian", plugin: "active", settings: "default" }
  steps:
    - action: "modify settings via settings tab UI"
      expected: "settings object updated in memory"
    - action: "trigger saveSettings()"
      expected: "data.json written to plugin directory"
    - action: "deactivate and reactivate plugin"
      expected: "loadSettings() reads persisted values"
    - action: "compare loaded settings to saved settings"
      expected: "all values match, no data loss"
  verify: "settings roundtrip is lossless"

- test: "Invalid settings values are rejected with validation feedback"
  type: unit
  setup: { host: "obsidian", plugin: "active" }
  steps:
    - action: "set refreshInterval to -1"
      expected: "validation rejects with 'Must be a positive number'"
    - action: "set apiKey to string longer than max_length"
      expected: "validation rejects with 'API key too long'"
    - action: "verify settings unchanged"
      expected: "previous valid values preserved"
  verify: "invalid input never persists to data.json"
```

### Host API Compatibility Tests

```yaml
- test: "Plugin uses only APIs available in minimum supported host version"
  type: unit
  setup: { host: "obsidian", version: "minimum_supported" }
  steps:
    - action: "activate plugin against minimum host version"
      expected: "no undefined API calls, no missing method errors"
    - action: "exercise all features"
      expected: "all features work or degrade gracefully"
  verify: "zero runtime errors on minimum host version"

- test: "Plugin gracefully degrades when optional API is unavailable"
  type: unit
  setup: { host: "obsidian", version: "1.4", missing_api: "app.workspace.getActiveViewOfType" }
  steps:
    - action: "invoke feature that uses optional API"
      expected: "feature skipped or alternative path taken"
    - action: "verify no thrown errors"
      expected: "plugin logs warning but continues operating"
  verify: "core functionality intact, optional feature clearly disabled"
```

### Migration Tests

```yaml
- test: "Settings migrate from v1 schema to v2 schema on update"
  type: integration
  setup: { host: "obsidian", settings_version: "v1", settings: { oldKey: "value", legacyFlag: true } }
  steps:
    - action: "activate plugin with v2 code reading v1 data.json"
      expected: "migration function detects v1 schema"
    - action: "verify migration transforms"
      expected: "oldKey renamed to newKey, legacyFlag removed, new defaults applied"
    - action: "verify migrated data.json written"
      expected: "data.json contains v2 schema with version field"
  verify: "no data loss, new fields have correct defaults, old fields mapped"

- test: "Migration handles partially corrupted settings"
  type: unit
  setup: { host: "obsidian", settings: { version: "v1", featureEnabled: "not_a_boolean" } }
  steps:
    - action: "activate plugin triggering migration"
      expected: "corrupted field reset to default value"
    - action: "verify valid fields preserved"
      expected: "non-corrupted fields retain their values"
  verify: "migration completes without crash, user notified of reset fields"
```

### Performance Tests

```yaml
- test: "Plugin activation completes within acceptable startup budget"
  type: performance
  setup: { host: "obsidian", vault_size: "1000_files" }
  measurements:
    - metric: activation_time
      target_ms: 200
      max_ms: 500
    - metric: memory_delta_mb
      target_mb: 10
      max_mb: 25
    - metric: main_thread_block_ms
      target_ms: 50
      max_ms: 100
  verify: "host UI remains responsive during plugin activation"
```

### Conflict Detection Tests

```yaml
- test: "Plugin coexists with popular plugins without conflicts"
  type: integration
  setup: { host: "obsidian", other_plugins: ["dataview", "templater", "obsidian-git"] }
  steps:
    - action: "activate all plugins simultaneously"
      expected: "no command ID collisions, no shared global state corruption"
    - action: "invoke commands from each plugin"
      expected: "each plugin responds independently, no cross-contamination"
    - action: "check for CSS class conflicts"
      expected: "plugin styles scoped, no visual interference"
  verify: "all plugins functional, no console errors from conflicts"
```

### Host Mock Strategy

```yaml
mock_strategy:
  obsidian:
    framework: "obsidian-testing-framework or manual mocks"
    setup: |
      // Minimal Obsidian App mock for unit tests
      const mockApp = {
        vault: { read: jest.fn(), modify: jest.fn(), getAbstractFileByPath: jest.fn() },
        workspace: { getActiveViewOfType: jest.fn(), on: jest.fn(), activeLeaf: null },
        commands: { addCommand: jest.fn(), executeCommandById: jest.fn() },
        setting: { addPluginSettingTab: jest.fn() },
      };
      const plugin = new MyPlugin(mockApp, mockManifest);
      await plugin.onload();
  vscode:
    framework: "@vscode/test-electron for integration, jest for unit"
    setup: |
      // VS Code API mock for unit tests
      const vscode = {
        commands: { registerCommand: jest.fn(), executeCommand: jest.fn() },
        window: { showInformationMessage: jest.fn(), createTreeView: jest.fn() },
        workspace: { getConfiguration: jest.fn().mockReturnValue({ get: jest.fn() }) },
        ExtensionContext: { subscriptions: [], globalState: { get: jest.fn(), update: jest.fn() } },
      };
      jest.mock("vscode", () => vscode);
  wordpress:
    framework: "WP-CLI + PHPUnit with WordPress test suite"
    setup: |
      // WordPress mock via WP test suite bootstrap
      // tests/bootstrap.php
      $_tests_dir = getenv('WP_TESTS_DIR') ?: '/tmp/wordpress-tests-lib';
      require_once $_tests_dir . '/includes/bootstrap.php';
      require dirname(__DIR__) . '/my-plugin.php';
  figma:
    framework: "figma-plugin-testing-library or manual mocks"
    setup: |
      // Figma API mock
      const figma = {
        currentPage: { selection: [], children: [] },
        createRectangle: jest.fn(),
        notify: jest.fn(),
        ui: { postMessage: jest.fn(), onmessage: null },
      };
      globalThis.figma = figma;
```

---

## Phase 10 Additions: Sprint Planning

### Common Phase Ordering

1. **Project setup** — host template, build config, manifest/plugin definition
2. **Core logic** — business logic independent of host APIs
3. **Host integration** — lifecycle hooks, command registration, API usage
4. **Settings** — settings schema, UI, persistence, migration
5. **UI elements** — sidebar, panel, status bar, modals
6. **Testing** — host mocks, lifecycle tests, integration tests
7. **Distribution** — marketplace submission, README, screenshots

---

## Phase 11 Additions: Project Scaffolding

### Additional Files

| File | Content |
|------|---------|
| `specs/host-api.md` | All host APIs used with version requirements |
| `specs/settings-schema.md` | Settings keys, types, defaults, validation |
| `specs/commands.md` | Command registry with keybindings and context |

### CLAUDE.md Additions

```markdown
### Plugin Development Rules
- Check host API version before using features (graceful degradation)
- Cleanup ALL resources in deactivate/uninstall hooks
- Settings must have sensible defaults (work out of the box)
- Never block the host main thread (use async for heavy work)
- Test with minimum AND latest supported host version
- Follow host platform conventions for UI (don't reinvent patterns)
```
