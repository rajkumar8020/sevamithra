# Design System — SevaMitra AI

## 1. Colour System (`frontend/src/styles/tokens.css`)

| Token | Value | Role |
|---|---|---|
| `--ink` | `#2C3531` | Primary text, headings, two-tier header, trust band, footer |
| `--ink-muted` | `rgba(44, 53, 49, 0.78)` | Secondary/helper copy |
| `--ink-soft` | `rgba(44, 53, 49, 0.62)` | Tertiary metadata |
| `--teal` | `#116466` | Links, active nav pill, eyebrow labels, focus border, primary accents |
| `--teal-dark` | `#0C4B4D` | Primary button gradient base & hover state |
| `--gradient-teal` | `linear-gradient(180deg, #157678 0%, #0C4B4D 100%)` | Primary button top-light fill |
| `--sand` | `#D9B08C` | Warm card borders (`--border-warm`, `--border-warm-soft`), `Sample data` badge, nav hairline |
| `--peach` | `#FFCB9A` | Advisory banner, category icon circles, active language pill, focus outer ring |
| `--mist` | `#D1E8E2` | Hero gradient band, quick chips, sticky summary cards, subtle surfaces |
| `--bg` | `#EEF6F4` | Soft mist page tint |
| `--surface` | `#FFFFFF` | Card, form, and alternating section surface |

### Contrast Guardrails
- Always use `--ink` (`#2C3531`) on `--surface`, `--mist`, `--peach`, and `--sand`.
- Always use `--surface` (`#FFFFFF`) on `--teal` / `--teal-dark`.
- Never place `--ink` on `--teal`, `--surface` on `--sand`, or `--surface` on `--peach`.
- Eligibility never relies on colour alone: `EligibilityChip` renders an inline SVG icon + text (`Likely eligible`, `More information needed`, `Not eligible`, `Met`, `Unmet`, `Unknown`).

---

## 2. Typography Scale (`frontend/src/styles/tokens.css` & `base.css`)
- **Self-hosted `@fontsource` fonts:** `Poppins` (`600`, `700`), `Inter` (`400`, `500`, `600`), `Noto Sans Telugu` (`400`, `600`), `Noto Sans Devanagari` (`400`, `600`).
- `--fs-hero`: `clamp(2.25rem, 4vw, 3.25rem)` with `--lh-tight: 1.15` and `-0.01em` tracking on `h1` (reset to `0` for `te`/`hi`).
- `--fs-h1`: `2.25rem` | `--fs-h2`: `1.75rem` | `--fs-h3`: `1.375rem`
- `--fs-lead`: `1.2rem` | `--fs-body`: `1.0625rem` (`17px`+, `1.6` line-height; `1.75` for `html[lang='te']` & `html[lang='hi']`)
- `--fs-label`: `1.0625rem` | `--fs-sm`: `1rem` (`16px` floor for UI copy) | `--fs-eyebrow`: `0.875rem` (uppercase `0.08em` tracking in `--teal` semibold).

---

## 3. Spacing, Radii, Shadows, Motion & Components
- **8px Spacing grid:** `--sp-1` (`8px`) through `--sp-12` (`96px`), max container `1200px`.
- **Radii:** `--radius-card: 20px`, `--radius-control: 14px`, `--radius-pill: 999px`.
- **Borders:** Sand and mist tints (`--border-mist`, `--border-warm`, `--border-warm-soft`), never grey.
- **Shadows:** Layered soft `--ink` shadows (`6–12%` alpha) for `--shadow-sm`, `--shadow-md`, `--shadow-lg`; `--search-halo` (`0 0 0 4px rgba(17, 100, 102, 0.22)`) on search bar focus.
- **Motion:** Hero staggered entry (`60ms` stagger, `400ms` total), `4px` card hover lift, `2px` primary button hover lift, `180ms ease-out` transitions, disabled automatically under `@media (prefers-reduced-motion: reduce)`.
- **Reusable primitives (`frontend/src/components/`):**
  - `Header`: Sticky two-tier `--ink` header (brand + segmented language switcher on top; `44px` icon-pill nav links + `1px` `--sand` hairline below).
  - `Hero`: Full-width mist-to-white band with subtle `<4%` dot pattern, `58/42` split, `64px` pill search bar (`56px` stacked under `768px`), `44px` sparkle chips, and layered inline-SVG `"SAMPLE Citizen Action Plan"` preview card.
  - `Footer`: Structured `--ink` footer with brand block, link columns, copyright line, and unobtrusive backend health status pill.
  - `Notice`, `CategoryTile` (sliding arrow on hover), `SchemeCard` (`RankedSchemeCard`), `EligibilityChip`, `Button` (`52px` tall), `FormField`, `Icon` (`2px`-stroke 24px SVG sprite).
