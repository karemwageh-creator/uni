# University Library Design System: Documentation

## 1. Component specification sheets

### Button

| Item | Specification |
|---|---|
| **Required markup** | `<a class="button button--primary" href="...">` for navigation, or `<button class="button button--primary" type="...">` for actions. Always one variant class. |
| **Variants** | `button--primary` (filled), `button--secondary` (outlined) |
| **Sizes** | `button--sm`, default (no class), `button--lg` |
| **States** | Hover: `:hover`. Disabled: the `disabled` attribute (`:disabled`). Focus: global `:focus-visible` rule in base.css |
| **Tokens used** | `--color-action`, `--color-on-action`, `--color-surface`, `--space-1..4`, `--text-sm/base/lg`, `--radius-md`, `--duration-fast` |
| **Do not** | Do not add a `.disabled` class (use the `disabled` attribute). Do not set colours or padding in a page stylesheet. Do not use a link as a button for an action, or a button as a link for navigation. |

### Field

| Item | Specification |
|---|---|
| **Required markup** | `<label for="id">Text <input class="field field--outline" id="id" name="..."></label>`. Every field has a label and a matching `id`. |
| **Variants** | `field--outline` (white, full border), `field--filled` (grey background, bottom border) |
| **Sizes** | `field--sm`, default (no class), `field--lg` |
| **States** | Disabled: `disabled` attribute (`:disabled`). Invalid: `aria-invalid="true"` (`[aria-invalid="true"]`). Focus: global `:focus-visible` rule |
| **Tokens used** | `--color-border`, `--color-surface`, `--color-surface-alt`, `--color-danger`, `--color-text-muted`, `--space-1..4`, `--text-sm/base/lg`, `--radius-sm`, `--duration-base` |
| **Do not** | Do not add an `.is-invalid` class (set `aria-invalid`). Do not use a field without a label. Do not set `width` in a page stylesheet (use the grid). |

## 2. Governance note

**Adding a token.** First check that no existing token already has the role. Name the new token for its role (`--color-success`, not `--color-green`). Add it to `tokens.css` inside `@layer tokens`. If it is a colour, measure its contrast against every background it will sit on and write the ratios in a comment beside it; it must reach 4.5:1 for text or 3:1 for borders. A token with no stated role or no measured ratio is rejected.

**Adding a component.** Put it in `components.css` inside `@layer components`. It needs at least two variants, one size axis, and states read from the DOM. It must use tokens only, with no raw hex, pixel or rem values. Write its specification sheet in the form above before merging.

**Retiring a component.** Search all pages for its class. Replace each use with its successor, delete the rules, delete the specification sheet, and record the change here.

**Never allowed:** `!important`, styles in a page stylesheet, a `style` attribute, or a fifth utility. If a page needs something the system cannot do, the system changes, not the page.

## 3. Proof pages report

Both pages (`index.html`, `reserve.html`) use only the five stylesheets. No page has its own CSS.

### Moments I was tempted to add a rule outside the system

| # | Temptation | What I did instead |
|---|---|---|
| 1 | Add space between the label text and the input on the form | Added `margin-top: var(--space-1)` to `.field` itself (inside the system) |
| 2 | Add space above each form group and below the buttons | Used the existing utilities `mt-3`, `mt-4`, `mb-4` |
| 3 | Style the navigation list as a horizontal row | Added a `nav ul` rule to base.css with a reboot note, not a page rule |
| 4 | Make the three buttons on the home page different sizes by hand | Used the size axis (`button--sm`, `button--lg`) |

I did not concede any of these: each one was solved inside the system.

### Grid trade-off

The three service blocks on the home page are equal thirds, which one `grid-template-columns: repeat(3, 1fr)` declaration could also produce. I used the twelve-column grid for them on purpose: the same page needs the offset and the nested row in the opening-hours block, so one grid system serves the whole page. The cost is that three equal blocks need three `col-4` classes instead of one rule.

### Verification at three widths

Measured in Chromium (page width from `scrollWidth`, block positions from `getBoundingClientRect`). Widths are in pixels. No page has a horizontal scrollbar at any of the three widths.

| Page | 320 px | 768 px | 1,400 px |
|---|---|---|---|
| index.html | Pass. Four blocks stacked in one column, each 288 wide. Page width 320, no horizontal scroll. | Pass. Three service blocks in a row, each 235 wide. Opening hours 485 wide, starting at column 3 (141 from the left). Page width 768. | Pass. Three service blocks in a row, each 363 wide. Opening hours 741 wide, offset two columns, with its two nested halves 363 wide each. Page width 1,400. |
| reserve.html | Pass. The two fieldsets are stacked, each 288 wide. Page width 320. | Pass. The two fieldsets sit side by side, each 360 wide. Page width 768. | Pass. The two fieldsets sit side by side, each 552 wide. Page width 1,400. |
