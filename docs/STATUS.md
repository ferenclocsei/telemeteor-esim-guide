# Project status — where we are

_Last updated: 2026-12-11 · current release: `?v=70`_

A quick "pick up here" note so any new session (or teammate) is instantly in the
picture. Full detail lives in the other `docs/` files and the git history.

## What this is
An animated, multi-language, multi-device **eSIM setup guide + compatibility
checker + troubleshooter** for Telemeteor. Vanilla HTML/CSS/JS, **fully static,
no backend, no build step** — all content is data (`content/**`), so new
languages/devices/models are data edits, not code.

- **Repo (source of truth):** https://github.com/ferenclocsei/telemeteor-esim-guide
- **Live staging (GitHub Pages):** https://ferenclocsei.github.io/telemeteor-esim-guide/
- **Production plan:** telemeteor.com/esim-guide/ — devs copy the repo & deploy
  (see `DEV-QUICKSTART.md` / `INTEGRATION.md`). Not wired up yet.

## Languages
`hu`, `en`, `sr`, `hr` — string parity enforced (same keys in all four).
`hu`/`en` hand-written; `sr`/`hr` machine-drafted (`reviewMeta.machineDraft`) →
**still need a native review** before a hard public launch.
Host site hands off the language via `?lang=`, `window.TELEMETEOR_ESIM_LANG`,
`<html data-esim-lang>`, or postMessage (`telemeteor-esim:set-lang`).

## Device flows (content/structure/)
`ios`, `android-samsung`, `android-pixel`, **`android-xiaomi`** (own variant —
Xiaomi/Redmi/POCO, the most trouble), `android-generic`, plus `troubleshoot`.
Every guide flow: **before-you-start = the *#06#/EID capability check** →
**remove-old-esim** (delete an old eSIM first) → install steps → done.

## Compatibility DB (content/models/catalog.json)
250 models, `lastVerifiedDate` shown in the faint page footer (currently
2026-11-26). Verdicts `yes`/`region`/`no` + per-model `noteKeys`; ambiguous
same-name variants carry a `code` + `aliases` (e.g. Redmi Note 13 Pro **5G**
`2312DRA50G` = supported vs **4G** `23117RA68G` = not). Search is
typo/spacing-tolerant and matches model codes; no match → a "probably not
supported, verify with *#06#" card. **Hardware model codes** (`Build.MODEL` /
Settings → About → Model number, e.g. `SM-S921B`, `GC3VE`, `2211133G`) are
carried in `aliases` so a customer can paste the code instead of the name —
seeded for the common Samsung/Pixel/Xiaomi families (`aliases` is the search
key; codes from manufacturer sources + KHwang9883/MobileModels). This is our
own, offline lookup — we deliberately do **not** call Airalo's compatibility
API (no key exposed, nothing for Airalo to notice; our `*#06#`/EID check is
device-truthful and carrier-lock aware, both of which that API is not).

## Troubleshooter (content/structure/troubleshoot.json)
intro → **installed?** → No → **esim-check (*#06#/EID)** → no EID → "phone
doesn't support eSIM"; EID yes → **delete-old** → still failing → support.
"Installed, no internet" path: region → airplane → esim-on → data-line →
roaming → apn → network → restart → support.

## Recent work (newest first)
- Audit + fixes pass (2026-12-11, `?v=70`): **JS bugs** — DevicePicker no longer
  stacks the search listener on every language switch (`.oninput`); URL params
  `os/delivery/iosv` are validated against an allowlist (bad value → safe default,
  no blank guide); `DeliveryPicker.setLinkAvailable` no longer auto-advances into
  the guide (legacy-iOS + Quick-Link race fixed); `applyDetection` keeps the
  model-search callbacks; `updateContent` reads the effective delivery method
  after availability and has a load-failure fallback; the fallback notice now also
  covers static UI strings; **troubleshoot.js** gained load-error handling (broken
  JSON → usable message, not a blank screen). **Content** — removed the APN field
  (+ tap point) from the iOS manual-entry step/SVG (APN isn't part of a standard
  iOS eSIM profile); added the roaming activation-timing warning before the
  data-roaming step (5 OS, 4 langs); neutralised the unknown-device verdict
  ("We couldn't find this model…" + EID≠regional/carrier guarantee); made the
  source wording honest (manufacturer + provider + community, not "official
  manufacturer only") on both the compat disclaimer and the guide-verified line;
  softened the categorical US-Samsung note (S20/S21/Note20 US got eSIM via later
  firmware); clarified which apps the iOS QR long-press works in + Camera
  fallback. **Tests** — new `tools/data-audit.py` (string parity, placeholders,
  catalog code-resolution, troubleshoot-graph integrity, structure/SVG coverage;
  CI-friendly). All verified: flow-audit hu/en/sr/hr = 0, data-audit pass,
  browser functional checks (param validation, no auto-advance, single listener,
  APN-free manual screen, roaming warning on mobile). **Security §11 deferred**
  by the owner (repo stays public; no backend). No compatibility *status* changed.
- Model codes batch 3c — stragglers (2026-11-26, data-only): 19 verified codes
  across 9 models that needed one-by-one sourcing — Samsung S26 FE (`SM-S741B`)
  & XCover7 Pro (`SM-G766B`), Fairphone 5/4 (`FP5`/`FP4`), Nokia XR21/X30/G60 5G
  (`TA-…`), Xiaomi 17 Ultra (`2512BPNDAG`), Moto G Stylus 5G (`XT2419-…`).
  **204/250 models now carry codes.** Genuinely-unresolved leftovers (name
  search still works; add on a real customer report): Motorola Razr (2025),
  Oppo Find X3 (no global vanilla variant), Honor Magic8 Pro Air (too new),
  Asus ROG 9/9 Pro (shared ambiguous AI2501 base), TCL 50/50 Pro/60 XE NxtPaper
  (couldn't match the exact model number), and the "Oppo A-series/Lite" catch-all.
- Model codes batch 3b — Motorola (2026-11-22, data-only): 96 verified XT
  codes across 29 Motorola models (Razr, Edge, ThinkPhone, Moto G), stored as
  the full regional hyphen-suffix variants (e.g. `XT2507-1` = Edge 60 Pro,
  `XT2551-2` = Razr 60 Ultra) so the exact Settings "Model number" matches;
  China-Edition suffixes excluded. Source: ARYKTECH model-ID list, cross-checked
  vs DeviceAtlas/GSMArena on key models. **195/250 models now carry codes**
  (the ~37 iPhones never do). Skipped: Razr (2025) + Moto G Stylus 5G
  (ambiguous), and Nokia/TCL/Fairphone + a few stragglers (Xiaomi 17 Ultra,
  Oppo Find X3, Honor Magic8 Pro Air, Asus ROG 9/9 Pro, Samsung S26 FE /
  XCover7 Pro) — not reliably verifiable to the exact EU model number yet; name
  search still works, and we add a model's code when a real customer reports it.
- Model codes batch 3a (2026-11-22, data-only): extended the paste-your-code
  lookup beyond Samsung/Pixel/Xiaomi — 115 verified GLOBAL codes across 72
  models: OnePlus (`CPH…`), Oppo Find/Reno (`CPH…`), Honor Magic/number
  (`BVL-N49`…), Huawei (`ANA-NX9`…), Sony Xperia (`XQ-xx54/72`), Nothing
  (`A024`…), Vivo (`V2…`), Asus Zenfone, Realme (`RMX…`), and the older Pixels
  (6/5/4/3/2). Codes from KHwang9883/MobileModels global files; CN-only
  variants excluded (EU market). 166/250 models now carry codes. **Still
  without codes:** Motorola (31 — messy regional XT-codes, needs its own pass),
  Nokia, TCL, Fairphone, + a few stragglers (Xiaomi 17 Ultra, Oppo Find X3,
  Honor Magic8 Pro Air, Asus ROG 9/9 Pro, Samsung S26 FE / XCover7 Pro) — name
  search still works for all of them. `lastVerifiedDate` → 2026-11-22; no `?v`.
- Model codes batch 2 (2026-11-19, data-only): filled the remaining common
  Samsung gaps — 38 verified codes across 14 models: Galaxy S26 (`SM-S942B`) /
  S26+ (`SM-S947B`); Z Fold8 (`SM-F971B`), Z Fold8 Ultra (`SM-F976B`), Z Flip8
  (`SM-F776B`); the S21 family (`SM-G99xB`); and the S20 / S20 FE / Note 20
  families (5G `B` + 4G `F` intl variants). `lastVerifiedDate` → 2026-11-19; no
  `?v` bump (catalog is no-cache). Deferred still: S26 FE (likely not released
  yet) + XCover7 Pro (no verified code); other brands (Motorola/OnePlus/Oppo/
  Honor/Nothing…) have no codes yet — name search still works for all of them.
- Model-code lookup (2026-11-01, `?v=69`): customers can now paste their
  hardware model code (Settings → About phone → Model number) instead of the
  marketing name. **Phase 1 (data):** added 181 verified codes to `aliases`
  across 77 common Samsung (S22–S26 era + A/Z families), Pixel (7–11) and
  Xiaomi/Redmi/POCO models; `catalog.json` `lastVerifiedDate` → 2026-11-01,
  MobileModels added to `sources`. **Phase 2 (UI):** a search hint telling
  users they can enter the code + where to find it, and a neutral carrier-lock
  caveat on every positive verdict (`ui.os.search.hint`, `ui.compat.carrier-lock`,
  4 langs). No Airalo dependency — our own list + `*#06#`/EID. Verified: code
  search resolves each code to the right model, flow-audit hu+sr = 0, live check.
  Deliberately deferred: replicating this inside the telemeteor-support project.
- Freshness + copy fix (2026-10-28): re-verified for **iOS 27.2** (no eSIM-install
  changes — Siri/Messages/FaceTime only; iPhone Handoff note from iOS 27 still
  stands); catalog `lastVerifiedDate` → 2026-10-28, added **Honor Magic8 Pro /
  Magic8 Pro Air / Magic8 Lite** (region) → 250 models (most Oct flagships were
  already present: OnePlus 15, Oppo Find X9/Pro, Galaxy S26 FE, Nothing Phone 3).
  Fixed the misleading first-step title across all 5 OS variants + 4 langs: it
  checks eSIM *capability* (*#06#/EID), so "…van eSIM a telefonodban?" →
  "Először: eSIM-képes a telefonod?" (Xiaomi keeps the ROM nuance). Repo also
  relocated to `~/Downloads/Claude projektek/eSIM telepítési és beállítási kalauz`.

- iOS final step (2026-09-21): added `disable-data-switching` after
  `select-data-line-on-arrival` — on arrival, turn OFF "Allow Mobile Data
  Switching" so the phone never uses the other (home) SIM's data by accident
  (roaming charges). New illustration `ios/step-data-switching.svg` (fictional
  data) + `ios.disable-data-switching.*` / `screen.data-switching.*` strings, 4
  langs. Also added **iPhone Duo** to the catalog (Apple's first foldable,
  eSIM-only everywhere incl. China → esim yes, no china note). 247 models.
- Freshness pass (2026-09-21): re-verified sources (`check-sources.py --accept`);
  catalog `lastVerifiedDate` → 2026-09-21 (246 models, all current flagships
  present — iPhone 18 Pro/Max, Galaxy S26 line, Pixel 11 line, Z Fold8/Flip8;
  nothing major new since the 09-09 refresh). **iOS 27** (released 2026-09-14):
  core QR/manual install is unchanged; the one change is extra options on the
  "Add eSIM" screen (transfer from iPhone/Android, new **iPhone Handoff** /
  companion eSIM — carrier-gated, not relevant to a travel data eSIM). Added a
  note on the iOS `add-cellular-plan-manual` step (all 4 langs) to skip those and
  choose "Enter Details Manually"; `content/structure/ios.json` osVersionRange →
  iOS 12.1–27, lastVerifiedDate → 2026-09-21. (The animation experiment was
  reverted on 2026-09-20 — see git `ba2d6d0`.)
- Card refinement (2026-09-11, `?v=68`): adopted the DS radius + elevation scales
  in `css/tokens.css` (radius.css/elevation.css) — full `--radius-xs…3xl` +
  `--shadow-xs…lg`/`--shadow-panel`/`--focus-ring`; cards go 20px→16px (DS content
  card) with the softer DS card shadow (`0 8px 24px rgba(24,39,70,.14)`). Pure
  token change, propagates via `--radius-card`/`--shadow-card`; no main.css edits.
- Brand reskin (2026-09-10, `?v=67`): adopted the **TeleMeteor Design System** —
  self-hosted **Montserrat** webfont (`assets/fonts/*.woff2`, subset Latin+Lat-Ext,
  6 weights; @font-face in `css/tokens.css`, `--font-sans`/`--font-display`).
  Palette was already brand (navy/blue/orange). Primary buttons stay **orange**
  (brand/webshop choice); orange `#FF6600` remains the tap-ring color; headings use
  the display face (800). flow-audit hu = 0; app-audit unchanged vs baseline (same
  10 pre-existing final-step timing artifacts). DS details: telemeteor-design-system memory.
- DB freshness pass (2026-09-09, `?v=66`): +15 released/announced eSIM models →
  246. Apple iPhone 18 Pro / 18 Pro Max; Samsung Galaxy S26 / S26+ / S26 Ultra,
  S26 FE, S25 FE, Z Fold8 Ultra / Fold8 / Flip8, Z Fold7 / Flip7; Google Pixel
  11 / 11 Pro / 11 Pro XL. `check-sources.py --accept` re-baselined.
- 1-page dev quick-start; English integration/deploy docs; host-site language
  hand-off (+ normalize codes, postMessage).
- Troubleshooter gated behind an eSIM-capability check before support.
- Xiaomi split into its own variant; model-code disambiguation (Redmi Note 13);
  typo-tolerant search + "probably unsupported" fallback; faint DB-updated footer.
- Custom hand-drawn line-icon set (js/icons.js) — no emoji as UI chrome anywhere.
- Animated phone screens (spinner/toggles/scan/checkmark/confetti), all
  `prefers-reduced-motion` aware.

## How to verify (regression harness, tools/)
Open with a local static server (`python3 -m http.server 8123` at repo root):
- `tools/flow-audit.html?lang=hu[&os=android-xiaomi]` — every step × os/delivery
  × language: missing strings, rings off-screen, ring-vs-label. Expect 0.
- `tools/app-audit.html?lang=hu` — walks the real app in an iframe at 375×812:
  nav below fold, stacked screens, empty titles. Expect nav ≤ ~778/812.
- `tools/icon-gallery.html`, `tools/svg-audit.html`, `tools/ts-audit.html` —
  visual grids. `tools/check-sources.py` — content-freshness watchdog.

## Hard rules (don't regress)
- **No real customer data** in the repo — ICCID/SM-DP+/EID/names are fictional.
- Bump `?v=NN` on every CSS/JS change (browsers cache aggressively).
- Keep string parity across the 4 languages.
- Repo is the source of truth — deploy *from* it; don't hand-edit a server copy.
- Deploying via GitHub Actions needs the `workflow` token scope (the assistant's
  token lacks it) — the ready workflow YAML is in `INTEGRATION.md`/`DEV-QUICKSTART.md`
  for a human to add.

## Open / next
- Wire telemeteor.com production deploy (devs; pick sub-path vs sub-domain, CI vs
  cron — `INTEGRATION.md` §3).
- Native `sr`/`hr` review.
- Possible future: Windows/Huawei device families; more model codes as concrete
  cases surface (add `code`+`aliases`+source).
- Optional: transfer repo to a Telemeteor GitHub org / add devs as collaborators.

## Other docs
`DEV-QUICKSTART.md` (1-page deploy), `INTEGRATION.md` (full integration/deploy),
`content-authoring-guide.md` (add a language/device/model; DB freshness process),
`research-todo.md` (open re-verification items + Xiaomi findings & sources).
