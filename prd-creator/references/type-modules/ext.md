# EXT Type Module — Browser Extension Projects

**Type ID:** `EXT`
**Activates when:** Project involves Chrome extensions, Firefox add-ons, cross-browser extensions
**Examples:** Ad blocker, productivity tool, content enhancer, developer tool, social media extension

---

## Key Concerns

| Concern | Why It Matters |
|---------|---------------|
| Manifest | Extension declaration file (MV3 for Chrome, MV2 fallback for Firefox) |
| Content scripts | Code injected into web pages (DOM access, page interaction) |
| Background scripts | Service worker (MV3) or background page (MV2) for persistent logic |
| Popup UI | Small bounded UI (max ~800x600px) triggered by extension icon |
| Options page | Settings and configuration interface |
| Browser APIs | chrome.*/browser.* APIs (tabs, storage, messaging, alarms, etc.) |
| Permissions | Required vs optional, justifications for Chrome Web Store review |
| Cross-origin | Host permissions, Content Security Policy |
| Messaging | Communication between content, background, and popup contexts |
| Store submission | Review process, listing metadata, screenshots |
| Updates | Version migration, data migration between versions |

---

## Phase 2 Additions: Architecture Questions

- **Manifest version?** MV3 (Chrome requirement) or MV2 (Firefox compatibility)?
- **Cross-browser?** Chrome-only or cross-browser (Chrome + Firefox + Edge)?
- **Content script scope?** All pages, specific domains, or user-configured?
- **Persistence needs?** chrome.storage.sync (cross-device) vs local vs IndexedDB?
- **Communication model?** Content ↔ background ↔ popup messaging patterns?
- **Permissions model?** All required upfront or optional (requested on use)?
- **Update strategy?** Auto-update behavior, data migration between versions?

---

## Phase 4 Additions: Flow Mapping

### Flow Representation

Extensions use a multi-context flow model:

```
[User Action / Page Load / Timer]
  → Content Script (DOM access, page context)
    ↔ Background Service Worker (browser APIs, persistent state)
      ↔ Popup UI (user interaction, settings display)
        → External API (if needed)
```

### Context Communication Map

```yaml
content_to_background:
  method: "chrome.runtime.sendMessage"
  payload: { type: "ACTION_NAME", data: {} }
  response: { success: true, result: {} }

background_to_content:
  method: "chrome.tabs.sendMessage"
  requires: "tabId"
  payload: { type: "UPDATE", data: {} }

popup_to_background:
  method: "chrome.runtime.sendMessage"
  payload: { type: "GET_STATUS" }
  response: { active: true, count: 42 }

content_to_popup:
  method: "via background relay (no direct communication)"
```

### Flow Documentation

For each user-facing flow:
```yaml
flow: "[name]"
trigger: "[user click | page load | timer | API event]"
contexts_involved: [content, background, popup]
steps:
  - context: "content"
    action: "[detect page element / inject UI]"
    sends_to: "background"
    message: { type: "[MSG_TYPE]" }
  - context: "background"
    action: "[process / call API / update storage]"
    responds_with: { result: "[data]" }
  - context: "content"
    action: "[update DOM based on response]"
error_handling:
  - "[context disconnected → retry with delay]"
  - "[API failure → show user notification]"
  - "[permission denied → request optional permission]"
```

---

## Phase 7 Additions: Detail Enrichment

### Manifest Specification (MV3)

```json
{
  "manifest_version": 3,
  "name": "[Extension Name]",
  "version": "[semver]",
  "description": "[max 132 chars for Chrome Web Store]",
  "permissions": ["storage", "activeTab"],
  "optional_permissions": ["tabs", "history"],
  "host_permissions": ["https://*.example.com/*"],
  "background": {
    "service_worker": "background.js",
    "type": "module"
  },
  "content_scripts": [
    {
      "matches": ["https://*.example.com/*"],
      "js": ["content.js"],
      "css": ["content.css"],
      "run_at": "document_idle"
    }
  ],
  "action": {
    "default_popup": "popup.html",
    "default_icon": { "16": "icons/16.png", "48": "icons/48.png", "128": "icons/128.png" }
  },
  "options_page": "options.html",
  "icons": { "16": "icons/16.png", "48": "icons/48.png", "128": "icons/128.png" }
}
```

### Permission Justifications

Every permission must have a justification (Chrome Web Store requires these):

| Permission | Justification Template |
|------------|----------------------|
| `storage` | "Stores user preferences and extension state locally" |
| `activeTab` | "Reads content of the current tab when user clicks extension icon" |
| `tabs` | "Accesses tab URLs to [specific function requiring URL access]" |
| `history` | "Reads browsing history to [specific feature]" |
| `notifications` | "Shows desktop notifications when [specific trigger]" |
| `host_permissions` | "Accesses [domain] to [specific API call or page modification]" |

### Content Script Specifications

For each content script:
```yaml
content_script: "[name]"
matches: ["https://*.example.com/*"]
run_at: "document_idle | document_start | document_end"
all_frames: false
css_injected: ["styles to inject"]
dom_modifications:
  - selector: "[CSS selector]"
    action: "[insert | modify | remove | observe]"
    element: "[HTML to inject or modification to make]"
isolation: "ISOLATED | MAIN"
cleanup: "[what to undo when extension disabled/page unloads]"
```

### Popup UI Specifications

```yaml
popup:
  dimensions: "[width]x[height]px (max ~800x600)"
  states:
    - name: "loading"
      shows: "[spinner or skeleton]"
    - name: "active"
      shows: "[main interface]"
    - name: "error"
      shows: "[error message with retry]"
    - name: "not_applicable"
      shows: "[message when extension doesn't apply to current page]"
  interactions:
    - element: "[button/toggle/input]"
      action: "[what happens on click]"
      sends_message: { type: "[MSG_TYPE]" }
```

### Storage Schema

```yaml
storage_sync:  # cross-device, 100KB limit
  settings:
    theme: { type: "string", default: "auto", values: ["light", "dark", "auto"] }
    enabled: { type: "boolean", default: true }

storage_local:  # device-only, 5MB limit
  cache:
    lastFetch: { type: "number", description: "timestamp of last API call" }
    data: { type: "object", description: "cached API response" }
```

### Message Protocol

Define all message types:
```typescript
type Message =
  | { type: "GET_STATUS"; }
  | { type: "STATUS_RESPONSE"; data: { active: boolean; count: number } }
  | { type: "TOGGLE_FEATURE"; feature: string; enabled: boolean }
  | { type: "PAGE_DATA"; url: string; title: string; content: string }
  | { type: "ERROR"; code: string; message: string };
```

---

## Phase 8 Additions: Data Architecture

### Storage Schema

```typescript
// chrome.storage.sync schema (cross-device)
interface SyncStorage {
  settings: {
    enabled: boolean;
    theme: "light" | "dark" | "auto";
    // user preferences
  };
}

// chrome.storage.local schema (device-only)
interface LocalStorage {
  cache: {
    [key: string]: {
      data: unknown;
      fetchedAt: number;
      expiresAt: number;
    };
  };
  state: {
    lastActiveTab: number;
    sessionData: Record<string, unknown>;
  };
}
```

### Message Payload Types

Define TypeScript types for all inter-context messages.

### Migration Strategy

```yaml
migrations:
  - from_version: "1.0.0"
    to_version: "1.1.0"
    changes:
      - "Rename storage key 'prefs' to 'settings'"
      - "Add default value for new 'theme' setting"
    migration_code: "Run on install/update event in background"
```

---

## Phase 9 Additions: Test Specification

### Type-Specific Tests

| Test Category | What to Verify | Tool |
|--------------|----------------|------|
| Manifest validation | Valid MV3 manifest, required fields present | Unit test |
| Permission tests | Minimum permissions for functionality | Manual review |
| Content script injection | Scripts inject on correct pages, not others | Playwright + extension |
| Message passing | All message types handled in all contexts | Unit test |
| Storage operations | Read/write/sync works correctly | Unit test |
| Cross-browser | Works in Chrome AND Firefox (if cross-browser) | Playwright multi-browser |
| Popup UI | All states render, interactions work | Playwright |
| Options page | Settings save and apply correctly | Playwright |
| Update migration | Data migrates correctly between versions | Integration test |
| CSP compliance | No CSP violations in any context | Chrome DevTools audit |

### Playwright Extension Testing

```typescript
// Load extension in Playwright
const context = await chromium.launchPersistentContext("", {
  headless: false,
  args: [
    `--disable-extensions-except=${extensionPath}`,
    `--load-extension=${extensionPath}`,
  ],
});
```

---

## Phase 10 Additions: Sprint Planning

### Common Phase Ordering

1. **Manifest + project setup** — manifest.json, build config, icons
2. **Background service worker** — core logic, storage, API calls
3. **Content scripts** — DOM interaction, page detection
4. **Popup UI** — user interface, settings display
5. **Options page** — full settings management
6. **Message passing** — connect all contexts
7. **Testing** — Playwright with extension loaded
8. **Store submission prep** — screenshots, description, privacy policy

---

## Phase 11 Additions: Project Scaffolding

### Additional Files

| File | Content |
|------|---------|
| `specs/manifest.md` | Complete manifest with permission justifications |
| `specs/content-scripts.md` | Injection targets, DOM modifications, cleanup |
| `specs/message-protocol.md` | All message types between contexts |

### CLAUDE.md Additions

```markdown
### Browser Extension Rules
- Manifest V3 required for Chrome (service worker, not background page)
- Request minimum permissions (use optional_permissions for non-critical)
- Every host_permission needs a justification for store review
- Content scripts must clean up on disable/uninstall
- Test with Playwright using --load-extension flag
- No eval() or inline scripts (MV3 CSP restriction)
```
