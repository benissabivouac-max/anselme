# CLAUDE.md

Guidance for AI assistants working in this repository.

## What this is

Marketing site for **Anselme**, a two-person studio (Ben Bivouac, Tom Gauthier) that
sells three things: premium websites, ongoing SEO/growth support, and Apple tech
concierge service. Target clients are French SMBs — law firms, real estate
agencies, restaurants, independents.

It is a **single-page, zero-dependency static site**. One HTML file, one CSS file,
one JS file, four images. There is no build step, no package manager, no test
suite, no CI, and no framework.

```
index.html        # entire page: markup + inline three.js hero module
css/style.css     # all styling (~715 lines, hand-written, no preprocessor)
js/main.js        # i18n toggle, nav, mobile menu, magnetic buttons, scroll reveal
img/work/*.jpg    # screenshots for the four "Selected Work" cards
```

## Running it

Open `index.html` directly, or serve the folder:

```bash
python3 -m http.server 8000     # then visit http://localhost:8000
```

A static server is preferable to `file://` because the hero uses an ES module
import, which some browsers restrict under the file protocol.

Verification is manual — load the page, check the section you changed at desktop
and mobile widths, and toggle FR/EN. Nothing lints or builds this repo.

## Bilingual content — read this before editing any text

Every user-facing string lives in `index.html` twice:

- **French** is the element's inner HTML (the authored default in the source).
- **English** is the `data-en` attribute on the same element (76 of them today).

`js/main.js` swaps them:

```js
if (!el.dataset.fr) el.dataset.fr = el.innerHTML;   // French captured lazily, once
el.innerHTML = lang === "en" ? el.dataset.en : el.dataset.fr;
```

Rules that follow from this:

1. **Any element with visible text needs both.** Write the French inline and add a
   matching `data-en`. An element with no `data-en` is simply never translated —
   it stays French in both modes. Only genuinely language-neutral text (brand
   names like "Anselme", "FRX Detailing", the email address) may omit it.
2. **French goes in the HTML, not in `data-fr`.** Never author a `data-fr`
   attribute by hand; the script owns it and populates it from `innerHTML` at
   runtime. Hardcoding one will be respected and will silently shadow your markup.
3. **`data-en` values are injected via `innerHTML`**, so inline markup works and is
   used — e.g. `data-en="Websites that grow <em>your business</em>..."`. Keep the
   same `<em>` structure in both languages; the `<em>` in headings is what renders
   the italic Instrument Serif accent.
4. **Escape entities in attributes** the same way as in the body (`&amp;`, `&rsquo;`
   style apostrophes as literal `'`). Existing lines are the reference.
5. **The default language is English.** `localStorage["anselme-lang"]` is read at
   load; anything other than the literal `"fr"` resolves to `"en"`. The `active`
   class on `.lang-en` in `index.html` is pre-set to match that default — if the
   default ever changes, move that class too.

## JavaScript conventions

`js/main.js` is a single IIFE in `"use strict"` mode, written in ES5 style
(`var`, `function`, no arrow functions, no optional chaining). Match that style
when editing it — it is deliberately plain so it runs everywhere without
transpilation. The inline hero script in `index.html` is the exception: it is a
`<script type="module">` and uses modern syntax.

Five independent blocks, each delimited by a `/* ---------- Name ---------- */`
comment: language toggle, nav scroll state, mobile menu, magnetic buttons, scroll
reveal. Add new behavior as another such block rather than threading it into an
existing one.

Behavioral details worth preserving:

- Scroll listeners are registered `{ passive: true }`. Keep that.
- Magnetic buttons only activate under `(pointer: fine)` — never on touch.
- Scroll reveal uses `IntersectionObserver` with an explicit fallback that marks
  everything `visible` when the API is missing. Elements are unobserved after
  first reveal, so the animation runs once.
- Nav gains `.scrolled` past 12px; the burger toggles `.menu-open` on `#nav`
  (not on the links container), and any link click closes it.

## The hero animation

The three.js particle sphere lives inline at the bottom of `index.html`, importing
`three@0.160.0` from jsDelivr as an ES module. It is the only external runtime
dependency besides Google Fonts.

- The whole block is skipped when `prefers-reduced-motion: reduce` matches, and
  when `#hero-canvas` is absent. Any change must keep both guards.
- Quality is tiered by viewport width via `PROFILES` (mobile ≤600, tablet ≤1024,
  desktop): particle count 1400/1800/2600, pixel ratio capped at 1.5 or 2.0, plus
  per-device camera placement. Raising these has a direct mobile battery/FPS cost.
- Two point layers: cream `#f4f2ed` (main) and gold `#c9a876` (outer, for depth).
  Both match CSS custom properties — if the palette changes, change both places.
- Scroll drives `disperse` (0→1 across 80% of the hero height), which pushes
  particles outward along their radial direction and fades opacity.
- `PROFILES` is chosen once at load from `window.innerWidth`; only `resize()`
  reacts to resizing. A desktop→mobile resize does not downgrade quality — that
  is intentional, not a bug to "fix" casually.

## CSS conventions

Plain CSS, no preprocessor, no utility framework. Custom properties in `:root`
carry the palette: dark ink `#16140f`, cream `#f4f2ed`, gold `#c9a876` /
`#9c7e3a`, and a shared `--ease: cubic-bezier(0.16, 1, 0.3, 1)` used by nearly
every transition. Use the variables and the shared easing rather than new literals.

**Dark/light sections are theme-scoped, not separate components.** Each `<section>`
carries `.dark` or `.light`; `.section.light` redefines `--accent` and
`--accent-soft` locally and then overrides text colors for the components it
contains. When you add a component that appears in a light section, add its
selector to the `.section.light ...` override group near the top of the file —
otherwise it will render dim-on-cream and be unreadable.

Other things to match:

- Section order in the stylesheet mirrors the page order, under
  `/* ---------- SECTION ---------- */` banner comments. Put new rules in the
  matching place.
- Type scale uses `clamp()` for anything large; don't add fixed font sizes for
  headings.
- Stagger is done with `transition-delay` on `.reveal` by `nth-child` — the list
  currently covers children 1–4. A grid with a fifth card will reveal without
  stagger unless you extend those selectors.
- One responsive breakpoint does the layout work (`max-width: 860px`), plus a
  `max-width: 1024px` tweak for the hero canvas mask. Prefer these over new ones.
- A fixed noise overlay is painted with `body::before` (inline SVG data URI,
  `z-index: 500`, `pointer-events: none`). Anything that must sit above it needs a
  higher z-index; the nav at `z-index: 100` sits below it deliberately.

## Adding a "Selected Work" card

The grid in `#work` holds one `<a class="work-card">` per project, each containing
a fake browser chrome (`.browser-bar` with three `.traffic` dots and a
`.browser-url` label) and a screenshot. To add one:

1. Drop the screenshot in `img/work/`, keeping the existing files' rough weight
   (they are ~40KB each; the whole folder is 168KB).
2. Copy an existing card, update the `href` (keep `target="_blank"` and
   `rel="noopener noreferrer"`), the `.browser-url` text, the `<img src>`/`alt`,
   and the `.tag` — `Premium` or `Essential`, matching the two client tiers.
3. Keep `loading="lazy"` on the image and `data-en` on the description.
4. Add a `.browser-preview-N` rule in the stylesheet for the fifth card's radial
   gradient tint, and extend the `.reveal` `nth-child` delay list.
5. If the count changes, the "04 — Projets en ligne" stat in `#highlight` is
   hardcoded in both languages and needs updating too.

## Content facts (keep consistent across FR and EN)

- Contact email: `bmsinesspro@gmail.com` — appears as both the `mailto:` and the
  visible button label in `#contact`.
- Four live projects: FRX Detailing, Espace Gold Change, Les Caudalies, Vichy
  Immobilier. Client tiers are Premium and Essential.
- Testimonials in `#proof` are intentional placeholders (`.card-placeholder`,
  "Bientôt" / "Coming soon"). Don't invent quotes to fill them.
- Footer copyright year is hardcoded in `index.html`.

## Git workflow

Default branch is `main`. Work on the branch you were assigned, commit with a
descriptive message, and push with `git push -u origin <branch>`. Do not open a
pull request unless asked.
