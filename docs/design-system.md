# Design System — SevaMitra AI

## 1. Colour & Background System (`frontend/src/styles/tokens.css`)

### Brand Five (Buttons, Links, Icons, Borders, Text)
| Token | Value | Role |
|---|---|---|
| `--ink` | `#2C3531` | Primary text and headings on light surfaces |
| `--ink-muted` | `rgba(44, 53, 49, 0.78)` | Secondary/helper copy |
| `--ink-soft` | `rgba(44, 53, 49, 0.62)` | Tertiary metadata |
| `--teal` | `#116466` | Links, active nav pill, focus border, hero highlight |
| `--teal-dark` | `#0C4B4D` | Eyebrow labels on light surfaces, primary button hover |
| `--gradient-teal` | `linear-gradient(180deg, #157678 0%, #0C4B4D 100%)` | Primary button top-light fill |
| `--sand` | `#D9B08C` | Warm card borders (`--border-warm`, `--border-warm-soft`), `Sample data` badge |
| `--peach` | `#FFCB9A` | Section underline bar (`48×4px`), category icon circles, active language pill, focus ring |
| `--mist` | `#D1E8E2` | Light text on dark surfaces, subtle borders |

### Background System (Surfaces Only)
| Token | Value | Role |
|---|---|---|
| `--bg-page` | `#FBF7F1` | Default warm ivory page background, FeatureHighlights & Results sections |
| `--bg-cream` | `#F3EBDD` | Hero gradient start, Categories & FAQ bands |
| `--bg-sage` | `#EAF3F0` | Hero gradient end, How It Works band, sticky summary panels |
| `--bg-sage-deep` | `#DCEBE6` | Form input fills, quick example chips, nav hover fill, subtle panels |
| `--bg-peach-tint` | `#FFF1E0` | Advisory banner, warm notices, error alerts |
| `--bg-deep-teal` | `#0B3B3D` | Trust band dark surface |
| `--bg-deep-ink` | `#1F2926` | Two-tier header and footer dark surface |
| `--surface` | `#FFFFFF` | Elevated cards sitting on tinted backgrounds |

---

## 2. Typography V3 (`html { font-size: 112.5%; }` — 18px root)
- **Self-hosted `@fontsource` fonts:** `Plus Jakarta Sans` (`600`, `700`, `800`), `Inter` (`400`, `500`, `600`), `Noto Sans Telugu` (`400`, `600`), `Noto Sans Devanagari` (`400`, `600`).
- **Fluid Scale (all in `rem`, zero `px` font-sizes):**
  - `--fs-display`: `clamp(2.75rem, 4.6vw, 4rem)` · weight `800` · Hero title
  - `--fs-h1`: `clamp(2.25rem, 3.6vw, 2.875rem)` · weight `700` · Page titles
  - `--fs-h2`: `clamp(1.875rem, 2.8vw, 2.25rem)` · weight `700` · Section titles (with `48×4px` `--peach` bar)
  - `--fs-h3`: `1.5rem` · weight `700` · Card titles
  - `--fs-lead`: `1.4rem` · weight `400` · Intro paragraphs
  - `--fs-body`: `1.2rem` (`~21.6px`) · weight `400` · Body paragraphs (`72ch` max measure)
  - `--fs-ui`: `1.15rem` · weight `600` · Nav, buttons, labels, inputs
  - `--fs-small`: `1.05rem` · weight `400` · Helper copy, meta, footer, chips
  - `--fs-eyebrow`: `1rem` · weight `700` · Uppercase `0.1em` tracking in `--teal-dark`
- **Indic scripts (`html[lang='te']`, `html[lang='hi']`):** line-height `1.8`, heading weight `600`, `0` tracking, `+1px` body/UI/small size.

---

## 3. Container, Control Dimensions & Components
- **Fluid Container:** `--container-max: 1680px`, `--container-pad: clamp(24px, 4vw, 72px)`. Shared by Header (`topTier` + `navInner`), Notice banner, Layout `main`, Hero `inner`, HomePage bands, and Footer `inner`.
- **Header & Nav:** `--topbar-height: 88px` (`56px` lotus, `1.75rem` wordmark), `--nav-height: 72px` (`52px` pills with `24px` horizontal padding & `20px` icons). **Profile** (`/onboarding`) sits at the far right end (`margin-inline-start: auto`, teal fill, white text, user icon, chevron) and stays pinned right on `< 1024px`.
- **Controls:** `--ctrl-height: 60px` (buttons, inputs, selects), `--ctrl-height-sm: 48px`, `--ctrl-height-search: 72px` (hero pill bar, `1.3rem` input text), `28px` checkboxes/radios with `48px` hit areas.
- **Presentational UI Features (`frontend/src/components/ui/`):**
  - `TextSizeControl`: Header `A- / A / A+` root size switcher (`localStorage` persisted).
  - `ScrollUtilities`: `3px` teal scroll progress bar fixed under the header + `56px` Back-to-Top circle button after `600px` scroll.
  - `Breadcrumbs`: URL-derived breadcrumb bar on inner pages.
  - `FeatureHighlights`: 4-card icon strip on Home.
  - `FaqAccordion`: 5 factual advisory-only Q&A items on Home.
  - `StickyMobileAction`: `< 768px` primary action bar via `IntersectionObserver`.
  - `UiPrimitives.module.css` + `.pageTransition`: Skeleton, empty/error card, toast/tooltip classes, and `200ms` route transition (`prefers-reduced-motion` compliant).
