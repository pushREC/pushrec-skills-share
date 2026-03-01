# WEB Type Module — PRD Creator v2.0

## When This Module Activates

Activated when Phase 1 classifies project as `WEB`. Load alongside the universal protocol in `references/guide.md`. Covers web applications: SaaS dashboards, marketing sites, marketplaces, portals, and any browser-rendered UI.

---

## Phase 2: Architecture Questions (Type-Specific)

Supplement the universal architecture questions with these WEB-specific questions:

1. **Rendering strategy:** Server-side rendering (SSR), client-side rendering (CSR), static site generation (SSG), or hybrid (ISR)? Trade-off: SSR = better SEO + initial load but higher server cost. CSR = simpler infra but worse SEO. SSG = fastest but no dynamic data.
2. **Authentication provider:** Clerk, NextAuth, Supabase Auth, Firebase Auth, custom? What identity data do you need (email, social login, MFA)?
3. **State management:** Server state (React Query / SWR / Convex reactive queries) vs client state (Zustand / Jotai / Redux)? How much client-side state exists?
4. **CSS framework:** Tailwind CSS, CSS Modules, styled-components, vanilla CSS? Does a design system or component library already exist?
5. **Component library:** shadcn/ui, Radix, Headless UI, Material UI, custom? Or building from scratch?

---

## Phase 4: Flow Mapping (Type-Specific)

### Screen-to-Screen Flows

For each user flow, map screens in sequence with transitions:

```
[Screen A] --(user action)--> [Screen B] --(system event)--> [Screen C]
             route: /path-a        route: /path-b        route: /path-c
             state: { data }       state: { data }       state: { data }
```

### Navigation Structure

Define the complete URL routing table:

| Route | Page | Auth Required | Layout | Data Dependencies |
|-------|------|--------------|--------|-------------------|
| `/` | Home | No | Marketing | None |
| `/dashboard` | Dashboard | Yes | App | user, projects |
| `/settings` | Settings | Yes | App | user, preferences |
| `/[slug]` | Dynamic page | Varies | App | entity by slug |

### Form Submission Flows

For every form:
- Fields with types and validation rules
- Submit action (POST endpoint or server action)
- Success path (redirect, toast, inline confirmation)
- Error path (field-level errors, form-level errors, network failure)
- Loading state during submission (button disabled, spinner)

### Wireframe Descriptions

For each unique screen, describe layout in structured text:

```
SCREEN: Dashboard (/dashboard)
├── Header: Logo (left), Navigation (center), User avatar + dropdown (right)
├── Sidebar: Navigation links, collapsible on mobile
├── Main Content:
│   ├── Summary Cards (3-column grid → stack on mobile)
│   ├── Data Table (sortable, filterable, paginated)
│   └── Action Bar (primary CTA right-aligned)
└── Footer: Copyright, links (hidden on mobile)
```

---

## Phase 7: Detail Enrichment (Type-Specific)

This is the most critical phase for WEB projects. Every visual element must be specified to eliminate implementer guesswork.

### Screen States (6 variants per data-driven screen)

For every screen that displays data, specify ALL six states:

| State | Trigger | What Renders |
|-------|---------|-------------|
| **Loading** | Data fetch in progress | Skeleton loader matching content shape. Specify: which elements show skeletons, animation style (pulse/shimmer), duration before timeout |
| **Empty** | Zero results, new user | Illustration + headline + body + CTA. Specify exact copy. Example: headline "No projects yet", body "Create your first project to get started.", CTA "Create Project" |
| **Error** | Fetch failure | Error message + retry action. Specify: icon, headline, body copy, retry button label, fallback if retry fails |
| **Partial** | Some data loaded, some failed | Loaded sections render normally, failed sections show inline error with retry. Specify per-section behavior |
| **Populated** | Data available | Full content render. This is the "normal" state — define layout, data binding, interactions |
| **Offline** | No network (if applicable) | Cached data with "offline" badge, or full offline message. Specify: what is cached, what requires network |

### Interaction States (6 variants per interactive element)

For buttons, links, inputs, cards, and all interactive elements:

| State | Visual Treatment |
|-------|-----------------|
| **Default** | Base appearance — colors, borders, typography |
| **Hover** | Color shift, shadow, cursor change. Specify: exact property changes |
| **Focus** | Visible focus ring (2px outline, offset 2px, brand color). Must be visible for keyboard navigation |
| **Active/Pressed** | Scale down (transform: scale(0.98)) or color darken. Specify: property, value |
| **Disabled** | Opacity 0.5, cursor: not-allowed, no hover/focus effects. Tooltip explaining why (if contextual) |
| **Loading** | Spinner replaces label or appears inline. Button remains disabled. Specify: spinner size, position |

### Animations and Transitions

For every animated element, specify:

```yaml
- element: "Modal overlay"
  property: opacity
  from: 0
  to: 1
  duration_ms: 200
  easing: ease-out
  delay_ms: 0

- element: "Modal panel"
  property: transform
  from: "translateY(16px) scale(0.95)"
  to: "translateY(0) scale(1)"
  duration_ms: 300
  easing: "cubic-bezier(0.16, 1, 0.3, 1)"
  delay_ms: 50

- element: "Page transition"
  property: opacity
  from: 0
  to: 1
  duration_ms: 150
  easing: ease-in
  delay_ms: 0
```

Guideline: micro-interactions under 300ms. Page transitions under 500ms. No animation > 1000ms unless progress-indicating.

### Copy Specification

Specify exact wording for every piece of UI text:

| Category | Where | Copy |
|----------|-------|------|
| **Error messages** | Form validation | "Email address is required", "Password must be at least 8 characters" |
| **Empty states** | Data screens | Headline + body + CTA (see Screen States above) |
| **CTAs** | Buttons, links | Use action verbs: "Create Project", "Save Changes", "Send Invitation" |
| **Placeholders** | Form inputs | Descriptive: "Enter your email address", not "Email..." |
| **Confirmations** | After actions | "Project created successfully", "Changes saved" |
| **Destructive confirmations** | Before delete | "Delete this project? This action cannot be undone." with "Cancel" (secondary) and "Delete" (destructive red) |
| **Tooltips** | Icons, truncated text | Brief, no period: "Edit project settings" |
| **Loading text** | Long operations | "Creating your project..." (present participle) |

### Accessibility Requirements

Every WEB project must specify:

1. **Keyboard navigation:** All interactive elements reachable via Tab. Logical tab order (left→right, top→bottom). Escape closes modals/dropdowns. Arrow keys navigate within groups (tabs, menus, radio buttons).

2. **Focus management:** Focus moves to modal content when opened. Focus returns to trigger element when modal closes. Skip-to-content link as first focusable element.

3. **Color contrast:** Text on background meets WCAG 2.1 AA (4.5:1 normal text, 3:1 large text). Interactive element boundaries meet 3:1 against adjacent colors.

4. **Touch targets:** Minimum 44x44px for all interactive elements on touch devices. Minimum 8px spacing between adjacent targets.

5. **Alternative text:** All images have descriptive alt text. Decorative images use `alt=""`. Icons paired with text use `aria-hidden="true"` on the icon.

6. **ARIA roles:** Landmark roles on major sections (banner, navigation, main, contentinfo). Dynamic content updates use `aria-live="polite"` (non-urgent) or `aria-live="assertive"` (urgent). Custom components (tabs, accordions, dialogs) use correct ARIA patterns.

7. **Screen reader announcements:** Form submission results announced. Page navigation announced. Toast notifications announced via aria-live region. Error count announced on form submission ("3 errors found").

### Responsive Layout Specification

Define layout changes at each breakpoint:

| Element | Desktop (>=1024px) | Tablet (768-1023px) | Mobile (<768px) |
|---------|-------------------|--------------------|-----------------|
| Navigation | Horizontal top bar | Horizontal top bar | Hamburger menu + drawer |
| Sidebar | Fixed left, 280px | Collapsible overlay | Hidden, hamburger |
| Content grid | 3 columns | 2 columns | 1 column, stacked |
| Data table | Full columns | Scroll horizontal | Card view per row |
| Modal | Centered, max-width 600px | Centered, 90% width | Full screen bottom sheet |
| Typography | base 16px | base 16px | base 16px, headings scale down |
| Touch targets | 36px min | 44px min | 44px min |

---

## Phase 8: Data Architecture (Type-Specific)

### Convex Schema (Smart Default)

Translate entities from Phase 3 into Convex schema:

```typescript
import { defineSchema, defineTable } from "convex/server";
import { v } from "convex/values";

export default defineSchema({
  users: defineTable({
    name: v.string(),
    email: v.string(),
    avatarUrl: v.optional(v.string()),
    role: v.union(v.literal("admin"), v.literal("member")),
    createdAt: v.number(),
  })
    .index("by_email", ["email"])
    .index("by_role", ["role"]),
});
```

Define indexes for every query pattern identified in Phase 4 flows.

### Frontend State Shape

Define client-side state that is NOT server-derived:

```typescript
interface AppState {
  sidebar: { isOpen: boolean; activeSection: string };
  modal: { type: string | null; props: Record<string, unknown> };
  toasts: Array<{ id: string; message: string; type: "success" | "error" | "info" }>;
  filters: { search: string; sortBy: string; sortOrder: "asc" | "desc" };
}
```

### API Response Types

Define TypeScript types for every data fetch:

```typescript
type ProjectListResponse = {
  projects: Array<{ id: string; name: string; status: string; updatedAt: number }>;
  totalCount: number;
  hasMore: boolean;
};
```

If using SQL instead of Convex, provide CREATE TABLE statements with constraints, indexes, and foreign keys.

---

## Phase 9: Test Specification (Type-Specific)

### Playwright E2E Tests

For every critical user flow, specify a Playwright test:

```typescript
import { test, expect } from "@playwright/test";

test("user can create a new project", async ({ page }) => {
  await page.goto("/dashboard");
  await page.getByRole("button", { name: "Create Project" }).click();
  await page.getByLabel("Project name").fill("My Project");
  await page.getByRole("button", { name: "Create" }).click();
  await expect(page.getByText("Project created successfully")).toBeVisible();
  await expect(page).toHaveURL(/\/projects\/[\w-]+/);
});
```

### Visual Regression Tests

Capture screenshot baselines for:
- Every unique page in populated state
- Key component states (modal open, dropdown expanded, error state)
- Each responsive breakpoint (desktop, tablet, mobile)

```typescript
test("dashboard visual baseline", async ({ page }) => {
  await page.goto("/dashboard");
  await expect(page).toHaveScreenshot("dashboard-populated.png", {
    maxDiffPixelRatio: 0.01,
  });
});
```

### Accessibility Audit

Run axe-core on every page:

```typescript
import AxeBuilder from "@axe-core/playwright";

test("dashboard has no accessibility violations", async ({ page }) => {
  await page.goto("/dashboard");
  const results = await new AxeBuilder({ page }).analyze();
  expect(results.violations).toEqual([]);
});
```

### Responsive Breakpoint Tests

Test each breakpoint for layout correctness:

```typescript
const breakpoints = [
  { name: "mobile", width: 375, height: 812 },
  { name: "tablet", width: 768, height: 1024 },
  { name: "desktop", width: 1440, height: 900 },
];

for (const bp of breakpoints) {
  test(`dashboard renders correctly at ${bp.name}`, async ({ page }) => {
    await page.setViewportSize({ width: bp.width, height: bp.height });
    await page.goto("/dashboard");
    await expect(page).toHaveScreenshot(`dashboard-${bp.name}.png`);
  });
}
```

---

## Phase 10: Sprint Planning (Type-Specific)

### Phase Ordering for WEB Projects

```
Phase 1: Data Foundation (schema, types, seed data)
Phase 2: API Routes / Server Actions (CRUD operations)
Phase 3: Shared Components (design system, layout, navigation)
Phase 4A-N: Page Implementation (one phase per page or feature area)
Phase N+1: Integration (connect pages, navigation, auth guards)
Phase N+2: E2E Tests + Accessibility Audit + Visual Regression
Phase N+3: Performance Optimization + Deployment Config
```

### Parallel Opportunities

Independent pages and components can be built in parallel waves:

```yaml
waves:
  - name: "Wave 1: Foundation"
    agents: 1
    phases: [data-schema, shared-components]
  - name: "Wave 2: Pages (parallel)"
    agents: 3
    phases: [dashboard-page, settings-page, landing-page]
    file_ownership:
      agent-1: { owns: ["src/app/dashboard/"], readonly: ["src/components/"] }
      agent-2: { owns: ["src/app/settings/"], readonly: ["src/components/"] }
      agent-3: { owns: ["src/app/(marketing)/"], readonly: ["src/components/"] }
  - name: "Wave 3: Integration + Testing"
    agents: 1
    phases: [integration, e2e-tests, accessibility, visual-regression]
```

### WEB-Specific Phase Sizing

- Schema + seed data: 5-10 min
- API routes (per resource): 5-10 min
- Shared component library: 10-15 min
- Page implementation (per page): 10-15 min
- E2E test suite: 10-15 min
- Accessibility audit + fixes: 5-10 min

---

## Phase 11: Project Scaffolding (Type-Specific)

### Additional Files for WEB Projects

**`specs/ui-specifications.md`** — Contains:
- Screen inventory (all screens with routes)
- Screen state definitions (all 6 states per screen)
- Interaction state definitions (all 6 states per element type)
- Animation specifications
- Copy specifications (all UI text)
- Responsive breakpoint table

**`specs/design-system.md`** — Contains:
- Color palette (hex values, semantic names, dark mode variants)
- Typography scale (font family, sizes, weights, line heights)
- Spacing scale (4px base unit, named tokens)
- Border radius scale
- Shadow scale
- Component inventory (button variants, input variants, card variants)
- Icon set and sizing conventions

**`playwright.config.ts`** — Contains:
- Base URL configuration
- Browser targets (Chromium, Firefox, WebKit)
- Viewport sizes for responsive testing
- Screenshot comparison thresholds
- Test directory and output paths
- Global setup/teardown (auth state, seed data)

---

*Type module version: 2.0.0*
*Applies to: SaaS dashboards, landing pages, marketplaces, portals, admin panels, any browser-rendered UI*
