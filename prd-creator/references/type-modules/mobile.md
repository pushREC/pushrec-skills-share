# MOBILE Type Module — Mobile Application Projects

**Type ID:** `MOBILE`
**Activates when:** Project targets iOS, Android, or cross-platform mobile devices
**Examples:** iOS app, Android app, React Native app, Flutter app, Expo app, PWA

---

## Key Concerns

| Concern | Why It Matters |
|---------|---------------|
| Screen specifications | Safe areas, notches, dynamic island, varying screen sizes |
| Gestures | Tap, long press, swipe, pinch, pan — touch-first interaction |
| Navigation | Tab bar, stack, drawer, modal — platform conventions |
| Offline mode | Local storage, sync strategy, conflict resolution |
| Push notifications | Permission flow, channels, deep links, silent pushes |
| Permissions | Camera, location, contacts, notifications — request timing |
| App lifecycle | Foreground, background, suspended, terminated states |
| Platform differences | iOS vs Android conventions, APIs, design patterns |
| Deep linking | Universal links (iOS), app links (Android), deferred deep links |
| App store requirements | Review guidelines, metadata, screenshots, privacy |
| Performance | Startup time, memory, battery, network efficiency |
| Accessibility | VoiceOver (iOS), TalkBack (Android), dynamic type, contrast |

---

## Phase 2 Additions: Architecture Questions

- **Platform?** iOS only, Android only, or cross-platform?
- **Framework?** React Native, Flutter, Swift/SwiftUI, Kotlin/Jetpack Compose, Expo?
- **Offline strategy?** Online-only, offline-first, or offline-capable?
- **State management?** Redux, Zustand, Riverpod, SwiftUI @State, ViewModel?
- **Backend?** BaaS (Firebase, Supabase, Convex) or custom API?
- **Auth?** Social login, email/password, biometric, passkey?
- **Push notifications?** FCM, APNs, OneSignal, Expo Notifications?
- **App store distribution?** App Store, Google Play, both, TestFlight/internal?
- **Minimum OS version?** iOS 16+, Android 10+, etc.?
- **Tablet support?** Phone-only or adaptive layouts for tablets?

---

## Phase 4 Additions: Flow Mapping

### Flow Representation

Mobile apps use Screen → Gesture → Transition flows:

```
[App Launch / Deep Link / Push Notification]
  → Screen (layout, data, states)
    → User Gesture (tap, swipe, type, scroll)
      → State Change (local state, navigation, API call)
        → Screen Transition (push, pop, modal, tab switch)
          → Side Effects (API sync, local storage, analytics)
```

### Navigation Graph

```yaml
navigation:
  type: "stack | tab | drawer | modal"
  root: "TabNavigator"
  screens:
    TabNavigator:
      type: tab
      tabs:
        - screen: "Home"
          icon: "home"
          badge: "unread_count"
        - screen: "Search"
          icon: "search"
        - screen: "Profile"
          icon: "person"
    HomeStack:
      type: stack
      screens:
        - Home → ItemDetail (push)
        - ItemDetail → EditItem (modal)
    AuthFlow:
      type: stack
      screens:
        - Login → Register (push)
        - Login → ForgotPassword (push)
        - Register → VerifyEmail (replace)
```

### Screen Documentation

For each screen:
```yaml
screen: "[ScreenName]"
route: "[/path/:param]"
parameters:
  - name: "[param]"
    type: "[type]"
    required: true|false
data_requirements:
  - source: "[API endpoint / local storage / computed]"
    loading_state: "[skeleton | spinner | placeholder]"
states:
  - loading: "[skeleton UI description]"
  - empty: "[empty state with illustration and CTA]"
  - error: "[error message with retry button]"
  - populated: "[main content layout]"
  - offline: "[cached data indicator + sync status]"
gestures:
  - gesture: "[pull to refresh | swipe to delete | long press]"
    action: "[what happens]"
    feedback: "[haptic | animation | sound]"
transitions:
  - target: "[next screen]"
    animation: "[push | modal | fade | slide]"
    trigger: "[tap on X | swipe right | button press]"
```

### Gesture Specifications

| Gesture | Action | Feedback | Cancel |
|---------|--------|----------|--------|
| Tap | Navigate / toggle / select | Haptic light | — |
| Long press | Context menu / reorder | Haptic medium | Drag away |
| Swipe left | Delete / archive | Red background reveal | Swipe back |
| Swipe right | Mark complete / favorite | Green background reveal | Swipe back |
| Pull down | Refresh data | Spinner animation | Release |
| Pinch | Zoom image / map | Scale transform | — |
| Pan | Reorder items / scrub | Item follows finger | Drop to cancel |

---

## Phase 7 Additions: Detail Enrichment

### Screen Specifications with Safe Areas

```yaml
screen: "[name]"
layout:
  safe_areas:
    top: "status bar + dynamic island (iPhone 14+) / notch (older)"
    bottom: "home indicator (38pt) on gesture-based devices"
  scroll: "vertical | horizontal | none"
  keyboard_behavior: "resize | pan | overlay"
  orientation: "portrait | landscape | both"
components:
  - type: "[list | card | form | header | fab]"
    position: "[top | center | bottom | floating]"
    content: "[detailed content specification]"
    states: "[all visual states]"
```

### Platform Differences Table

| Element | iOS | Android |
|---------|-----|---------|
| Navigation | UINavigationController (stack), UITabBarController (tabs) | Fragment + NavController, BottomNavigationView |
| Back button | Swipe from left edge, top-left back arrow | System back button / gesture |
| Status bar | Light/dark content, transparent | Light/dark, colored |
| Notifications | Badge on app icon, Notification Center | Status bar icon, notification drawer |
| Permissions | First request only, then Settings | Request each time, "Don't ask again" option |
| Typography | SF Pro (system), Dynamic Type sizes | Roboto (Material), Scalable text |
| Haptics | UIImpactFeedbackGenerator (light/medium/heavy) | VibrationEffect |
| Share | UIActivityViewController | Intent.ACTION_SEND |

### Push Notification Specifications

```yaml
notifications:
  permission_request:
    timing: "[on first launch | after first value moment | never auto]"
    pre_prompt: "[explain value before system dialog]"
    fallback: "[what to show if denied]"
  channels:  # Android notification channels
    - id: "messages"
      name: "Messages"
      importance: "high"
      sound: "default"
    - id: "updates"
      name: "Updates"
      importance: "default"
      sound: "none"
  payload_format:
    title: "[max 50 chars]"
    body: "[max 150 chars]"
    data: { deepLink: "/path/:id", type: "message" }
  deep_link_handling:
    - pattern: "/item/:id"
      screen: "ItemDetail"
      auth_required: true
```

### Offline Strategy

```yaml
offline:
  strategy: "offline-first | offline-capable | online-only"
  local_storage:
    technology: "[SQLite | Realm | Core Data | AsyncStorage | MMKV]"
    sync_direction: "bidirectional | server-wins | client-wins"
  sync:
    trigger: "[on connectivity restored | periodic | manual]"
    conflict_resolution: "[last-write-wins | server-wins | merge | user-choice]"
    queue: "[operations queued while offline]"
  indicators:
    offline_banner: "[show when no connectivity]"
    sync_status: "[syncing | synced | pending changes]"
    stale_data: "[show age of cached data]"
```

### App Lifecycle Handling

```yaml
lifecycle:
  foreground:
    actions: "[refresh data, resume timers, check auth]"
  background:
    actions: "[save state, pause timers, flush analytics]"
    background_tasks: "[sync, notifications, location]"
    time_limit: "30 seconds (iOS) / varies (Android)"
  suspended:
    preserved: "[in-memory state]"
    risk: "[may be killed by OS for memory]"
  terminated:
    on_relaunch: "[restore from persistent state, re-auth if needed]"
    deep_link: "[handle pending deep link on cold start]"
```

### Accessibility Requirements

```yaml
accessibility:
  screen_reader:
    ios: "VoiceOver"
    android: "TalkBack"
    requirements:
      - "All interactive elements have accessibility labels"
      - "Images have descriptive alt text"
      - "Custom components announce state changes"
      - "Navigation order matches visual order"
  dynamic_type:
    ios: "Support Dynamic Type sizes (UIContentSizeCategory)"
    android: "Support font scale up to 200%"
    requirements:
      - "Text scales with system setting"
      - "Layouts adapt (no clipping or overflow)"
      - "Minimum touch target: 44x44pt (iOS) / 48x48dp (Android)"
  contrast:
    minimum: "4.5:1 for body text"
    large_text: "3:1 for text >= 18pt"
  motion:
    reduce_motion: "Respect 'Reduce Motion' system setting"
    alternative: "Replace animations with fades or instant transitions"
```

---

## Phase 8 Additions: Data Architecture

### Local Database Schema

```typescript
// React Native with Watermelon DB / SQLite example
const schema = appSchema({
  version: 1,
  tables: [
    tableSchema({
      name: "items",
      columns: [
        { name: "server_id", type: "string", isIndexed: true },
        { name: "title", type: "string" },
        { name: "status", type: "string" },
        { name: "synced_at", type: "number", isOptional: true },
        { name: "updated_at", type: "number" },
        { name: "is_dirty", type: "boolean" }, // needs sync
      ],
    }),
  ],
});
```

### Sync Queue Schema

```yaml
sync_queue:
  - operation: "create | update | delete"
    entity: "[entity type]"
    local_id: "[local identifier]"
    payload: "[data to sync]"
    created_at: "[timestamp]"
    retry_count: 0
    status: "pending | syncing | failed | synced"
```

### Deep Link Routing Table

```yaml
deep_links:
  - pattern: "myapp://item/{id}"
    screen: "ItemDetail"
    params: { id: "string" }
    auth_required: true
    fallback: "App Store / Play Store listing"
  - pattern: "https://myapp.com/invite/{code}"
    screen: "AcceptInvite"
    params: { code: "string" }
    auth_required: false
    universal_link: true  # works with app installed or not
```

---

## Phase 9 Additions: Test Specification

### Screen Rendering Tests

```yaml
- test: "Home screen renders correctly on iPhone 15"
  type: e2e
  device: { platform: "ios", model: "iPhone 15", os: "17.0" }
  steps:
    - action: "launch app"
      expected: "splash screen shows for < 2s"
    - action: "wait for home screen"
      expected: "all data loaded, no skeleton visible"
    - action: "screenshot comparison"
      expected: "matches baseline within 2% pixel diff"
  verify: "no layout overflow, safe areas respected, dynamic island clear"

- test: "Home screen renders correctly on Pixel 4a (small Android)"
  type: e2e
  device: { platform: "android", model: "Pixel 4a", os: "13" }
  steps:
    - action: "launch app"
      expected: "splash screen shows for < 2s"
    - action: "wait for home screen"
      expected: "all data loaded, no skeleton visible"
    - action: "screenshot comparison"
      expected: "matches baseline within 2% pixel diff"
  verify: "no text clipping, navigation bar visible, status bar styled"

- test: "All screens render empty, loading, error, and populated states"
  type: e2e
  device: { platform: "ios", model: "iPhone 15", os: "17.0" }
  steps:
    - action: "navigate to each screen with mocked empty data"
      expected: "empty state illustration and CTA visible"
    - action: "navigate to each screen with slow network (3s delay)"
      expected: "skeleton or spinner visible during load"
    - action: "navigate to each screen with API error response"
      expected: "error message with retry button displayed"
    - action: "navigate to each screen with populated data"
      expected: "content rendered, scrollable, no overflow"
  verify: "every screen handles all 4 states without crash"
```

### Gesture Handling Tests

```yaml
- test: "Pull-to-refresh reloads data on list screens"
  type: e2e
  device: { platform: "ios", model: "iPhone 15", os: "17.0" }
  steps:
    - action: "navigate to list screen with stale data"
      expected: "list displays cached items"
    - action: "pull down on list"
      expected: "refresh spinner appears at top"
    - action: "wait for refresh to complete"
      expected: "spinner dismisses, data updated, haptic feedback fired"
  verify: "new data visible, scroll position preserved if list was scrolled"

- test: "Swipe-to-delete removes item with undo option"
  type: e2e
  device: { platform: "android", model: "Samsung Galaxy S24", os: "14" }
  steps:
    - action: "swipe left on list item"
      expected: "red delete background reveals behind item"
    - action: "complete swipe past threshold"
      expected: "item removed from list, snackbar shows 'Undo'"
    - action: "tap 'Undo' within 5 seconds"
      expected: "item restored to original position"
  verify: "delete only commits after undo timeout, animation smooth at 60fps"

- test: "Long press triggers context menu with correct actions"
  type: e2e
  device: { platform: "ios", model: "iPhone 15 Pro Max", os: "17.0" }
  steps:
    - action: "long press on list item for 500ms"
      expected: "haptic medium feedback fires"
    - action: "context menu appears"
      expected: "menu shows Edit, Share, Delete options"
    - action: "tap outside context menu"
      expected: "menu dismisses, no action taken"
  verify: "menu position adjusts to avoid screen edges"

- test: "Pinch-to-zoom works on image viewer"
  type: e2e
  device: { platform: "ios", model: "iPhone 15", os: "17.0" }
  steps:
    - action: "open image in full-screen viewer"
      expected: "image displayed at fit-to-screen scale"
    - action: "pinch outward to zoom in"
      expected: "image scales smoothly, max zoom 5x"
    - action: "double-tap to reset zoom"
      expected: "image returns to fit-to-screen with animation"
  verify: "pan enabled when zoomed, no jitter, respects min/max zoom bounds"
```

### Offline Behavior Tests

```yaml
- test: "App launches and displays cached data when offline"
  type: e2e
  device: { platform: "ios", model: "iPhone 15", os: "17.0" }
  setup: { network: "disabled", local_cache: "populated" }
  steps:
    - action: "launch app with no network connectivity"
      expected: "app starts without crash, home screen loads"
    - action: "verify cached data displayed"
      expected: "items from local DB visible, offline banner shown"
    - action: "attempt action that requires network (e.g., create item)"
      expected: "action queued locally, 'Will sync when online' indicator shown"
  verify: "no network error dialogs, all cached screens navigable"

- test: "Connection lost mid-action queues operation and syncs on reconnect"
  type: integration
  device: { platform: "android", model: "Pixel 4a", os: "13" }
  steps:
    - action: "start form submission with network enabled"
      expected: "form submission begins"
    - action: "disable network mid-request"
      expected: "operation added to sync queue, user sees 'Saved offline'"
    - action: "re-enable network"
      expected: "sync queue processes, pending operations submitted"
    - action: "verify server received data"
      expected: "server has correct data, local is_dirty flag cleared"
  verify: "no duplicate submissions, conflict resolution applied if needed"

- test: "Offline edits sync correctly and resolve conflicts"
  type: integration
  device: { platform: "ios", model: "iPhone 15", os: "17.0" }
  setup: { network: "disabled" }
  steps:
    - action: "edit item A title to 'Offline Title' while offline"
      expected: "local change saved, item marked is_dirty"
    - action: "simulate server-side edit of same item A to 'Server Title'"
      expected: "conflict exists upon reconnect"
    - action: "re-enable network and trigger sync"
      expected: "conflict resolution strategy applied (server-wins / merge / user-choice)"
    - action: "verify final state"
      expected: "item reflects resolved value, sync_queue empty"
  verify: "no data loss, conflict resolution matches configured strategy"
```

### Push Notification Tests

```yaml
- test: "Push notification displays correctly when app is in foreground"
  type: integration
  device: { platform: "ios", model: "iPhone 15", os: "17.0" }
  setup: { app_state: "foreground", notification_permission: "granted" }
  steps:
    - action: "send push notification with title and body"
      expected: "in-app banner displays notification content"
    - action: "tap in-app banner"
      expected: "navigates to deep link target screen"
  verify: "no system notification shown (foreground handled in-app), data refreshed"

- test: "Push notification from cold start navigates to correct screen"
  type: e2e
  device: { platform: "android", model: "Samsung Galaxy S24", os: "14" }
  setup: { app_state: "terminated" }
  steps:
    - action: "send push notification with deep link payload"
      expected: "notification appears in system tray"
    - action: "tap notification in system tray"
      expected: "app launches from cold start"
    - action: "wait for app initialization"
      expected: "app navigates directly to deep link target (not home screen)"
  verify: "auth check passes before showing target, back button returns to home"
```

### Deep Link Tests

```yaml
- test: "Universal link opens correct screen on cold start"
  type: e2e
  device: { platform: "ios", model: "iPhone 15", os: "17.0" }
  setup: { app_state: "terminated" }
  steps:
    - action: "open https://myapp.com/item/abc123 from Safari"
      expected: "app launches and initializes"
    - action: "wait for navigation"
      expected: "ItemDetail screen shown with item abc123 data loaded"
    - action: "tap back / swipe from left edge"
      expected: "navigates to Home screen (not back to Safari)"
  verify: "deep link params parsed correctly, auth required routes redirect to login"

- test: "App link resolves when app is already running in background"
  type: e2e
  device: { platform: "android", model: "Pixel 4a", os: "13" }
  setup: { app_state: "background", current_screen: "Profile" }
  steps:
    - action: "open myapp://invite/xyz789 from another app"
      expected: "app brought to foreground"
    - action: "wait for navigation"
      expected: "AcceptInvite screen shown with code xyz789"
    - action: "decline invite and navigate back"
      expected: "returns to Profile screen (previous state preserved)"
  verify: "navigation stack intact, no duplicate screen instances"
```

### Permission Flow Tests

```yaml
- test: "First camera permission request follows pre-prompt pattern"
  type: e2e
  device: { platform: "ios", model: "iPhone 15", os: "17.0" }
  setup: { camera_permission: "not_determined" }
  steps:
    - action: "tap button that requires camera"
      expected: "custom pre-prompt dialog explains why camera is needed"
    - action: "tap 'Allow' on pre-prompt"
      expected: "iOS system permission dialog appears"
    - action: "grant permission"
      expected: "camera opens immediately, no extra delay"
  verify: "pre-prompt only shown once, system dialog only triggered after user agrees"

- test: "Denied permission shows guidance to Settings and retries on return"
  type: e2e
  device: { platform: "android", model: "Pixel 4a", os: "13" }
  setup: { camera_permission: "denied_permanently" }
  steps:
    - action: "tap button that requires camera"
      expected: "dialog shows 'Camera access needed' with 'Open Settings' button"
    - action: "tap 'Open Settings'"
      expected: "system Settings app opens at app permissions page"
    - action: "enable camera permission in Settings and return to app"
      expected: "app detects permission granted, camera feature available"
  verify: "no crash on denied path, graceful fallback when user declines Settings redirect"
```

### Accessibility Tests

```yaml
- test: "Full VoiceOver navigation through primary flow"
  type: e2e
  device: { platform: "ios", model: "iPhone 15", os: "17.0" }
  setup: { voiceover: "enabled" }
  steps:
    - action: "swipe right through home screen elements"
      expected: "every interactive element announced with label and trait"
    - action: "double-tap on list item"
      expected: "navigates to detail screen, focus moves to heading"
    - action: "swipe right through detail screen"
      expected: "all content read in logical order, images have descriptive labels"
    - action: "activate back button"
      expected: "returns to list, focus restored to previously selected item"
  verify: "no unlabeled buttons, no focus traps, reading order matches visual order"

- test: "Dynamic Type scaling renders correctly at largest sizes"
  type: e2e
  device: { platform: "ios", model: "iPhone 15", os: "17.0" }
  setup: { text_size: "accessibility_extra_extra_extra_large" }
  steps:
    - action: "navigate to each screen"
      expected: "all text scales with system setting"
    - action: "verify no text truncation or overlap"
      expected: "layouts adapt (stacking, scrolling), no clipping"
    - action: "verify touch targets"
      expected: "all interactive elements >= 44x44pt despite text scaling"
  verify: "app fully usable at maximum Dynamic Type, no horizontal scroll on text"
```

### Device Matrix

```yaml
test_devices:
  ios:
    - device: "iPhone SE (3rd gen)"
      screen: "small (4.7in)"
      os: "16.0"
      purpose: "minimum screen size, minimum OS version"
      pass_criteria: "all screens render without clipping, touch targets >= 44pt"
    - device: "iPhone 15"
      screen: "standard (6.1in)"
      os: "17.0"
      purpose: "primary development/test target"
      pass_criteria: "baseline screenshots match, all tests pass"
    - device: "iPhone 15 Pro Max"
      screen: "large (6.7in)"
      os: "17.0"
      purpose: "large screen, Dynamic Island"
      pass_criteria: "Dynamic Island area clear, layouts use full width"
    - device: "iPad Air"
      screen: "tablet (10.9in)"
      os: "17.0"
      purpose: "tablet layout (if supported)"
      pass_criteria: "adaptive layout active, no phone-scaled UI"
  android:
    - device: "Pixel 4a"
      screen: "standard (5.81in)"
      os: "13 (API 33)"
      purpose: "stock Android reference device"
      pass_criteria: "all screens render correctly, navigation gestures work"
    - device: "Samsung Galaxy S24"
      screen: "large (6.2in)"
      os: "14 (API 34)"
      purpose: "popular OEM with custom UI layer"
      pass_criteria: "no Samsung One UI conflicts, edge panel compatible"
    - device: "Budget device (2GB RAM)"
      screen: "standard (6.0in)"
      os: "10 (API 29)"
      purpose: "minimum spec, low RAM, slow CPU"
      pass_criteria: "startup < 4s, no OOM crashes, scrolling >= 30fps"
  os_versions:
    ios:
      minimum: "16.0 — all features functional or gracefully degraded"
      latest: "17.x — all features fully functional, new APIs used where available"
    android:
      minimum: "10 (API 29) — core features work, newer APIs guarded"
      latest: "14 (API 34) — Material You theming, predictive back, all features"
```

---

## Phase 10 Additions: Sprint Planning

### Common Phase Ordering

1. **Navigation + routing** — navigation graph, deep link setup
2. **Data layer** — local DB schema, API client, sync engine
3. **Core screens** — main screens with all states
4. **Auth flow** — login, registration, session management
5. **Push notifications** — setup, handling, deep links
6. **Offline mode** — caching, sync queue, conflict resolution
7. **Platform polish** — iOS/Android differences, accessibility
8. **Testing** — device matrix, gestures, offline, a11y audit
9. **Store submission** — metadata, screenshots, privacy policy

### File Ownership for Parallel Agents

```yaml
agent-1: { owns: ["src/screens/home/", "src/screens/search/"], readonly: ["src/navigation/", "src/api/"] }
agent-2: { owns: ["src/screens/profile/", "src/screens/settings/"], readonly: ["src/navigation/", "src/api/"] }
agent-3: { owns: ["src/api/", "src/storage/", "src/sync/"], readonly: ["src/screens/"] }
```

---

## Phase 11 Additions: Project Scaffolding

### Additional Files

| File | Content |
|------|---------|
| `specs/screen-specifications.md` | All screens with states, gestures, transitions |
| `specs/offline-strategy.md` | Sync engine, conflict resolution, queue format |
| `specs/navigation-graph.md` | Complete navigation tree with parameters |
| `specs/platform-differences.md` | iOS vs Android behavior matrix |

### CLAUDE.md Additions

```markdown
### Mobile Development Rules
- Respect platform conventions (iOS Human Interface, Material Design)
- All interactive elements: minimum 44pt (iOS) / 48dp (Android) touch target
- Support Dynamic Type / font scaling (test at 200%)
- Handle all lifecycle states (foreground, background, terminated)
- Queue operations when offline, sync when connectivity returns
- Request permissions at point of use, not on first launch
- Test on minimum AND latest OS versions
- Test on small AND large screen sizes
- Respect Reduce Motion system setting for animations
```
