---
name: design-review
description: "Use when asked to review a UI, page, component, screenshot or PR for design quality, consistency or polish. Reads the project's own design system first, checks the real running page, and returns a short verdict with prioritized, fixable findings. Works on any product."
---

# Design review

Review UI the way a design engineer would: by looking at it, against the project's own system, with a short and specific verdict. Works on any product. Never assume a project's palette, components or naming.

## 1. Find the project's source of truth

Look for what the project already defines: `DESIGN.md`, rules or tokens file, theme or CSS variables, component library or showcase page, Figma link in the PR or README. Read the relevant parts.

- Project rules are authoritative. Cite them.
- Where the project has no rule, use the general standards below and say so: "no token for this; general rule applies".
- No design system at all: say so in the verdict and recommend converging. Don't invent one.

## 2. See it, don't guess

- Run the app or open the preview link and screenshot the real page. Never review from the diff alone.
- Check every reachable state: loading, empty, error, long text, many items, hover, selected, disabled, submitted. Seed fake data if needed.
- Review the whole page or flow the change touches. List the other pages that share the same pattern.

## 3. Standards

**Consistency**
- Same-role controls share height, padding, radius, stroke, icon weight and colour. Compare against neighbours.
- Not everything must be one size: about three button sizes is fine; drop near-duplicates.
- Type from a fixed scale. Flag near-identical sizes (11 vs 12 vs 10).

**Spacing and layout**
- Vertical centring, even gaps, no cramped clusters, no dead space. Check top vs bottom whitespace.
- Layout stays stable: fixed heights, no jump between tabs or states, no scroll when nothing overflows, inner areas scroll.
- Content is centred or aligned consistently inside full-width containers.
- Group by user task or mental model. Put a setting where it's acted on.

**Hierarchy and density**
- One clear primary action; weaken secondary ones. Fixed button positions.
- Each fact appears once, in its best place. Remove duplicated labels and low-information lines. When the repeated text is provenance or explanation (e.g. a data source on every row), prefer moving it to hover on the label or column header over deleting it outright.
- Separate with whitespace before size or weight. Keep size contrast moderate; large text doesn't also need heavy weight.
- If it reads as complex or unclear, remove content before restyling.

**Chrome**
- Question every divider, outline, shadow, gradient, and wrapper inside a wrapper.
- Inconsistent dividers are a defect.

**Colour**
- Few status colours, one neutral scale. No near-duplicate hues (a dirty orange next to the brand orange).
- One colour, one meaning. A selected state that clashes with a status dot is a defect.
- Strong highlight only where the user must act.
- Enough contrast to read at a glance. Don't over-correct either.
- Look for the "vibe-coded" smell: default gradients, colourful decoration, template cards. Prefer restrained and formal.

**Typography and assets**
- Display or decorative faces stay out of operational UI.
- Icons share one style and stroke weight. Images are sharp, not blurry or stretched.

**Interaction**
- Hover tooltips with about 0.5s delay, never click-triggered. Clicking outside closes popups. Pointer and cursor match the affordance.
- Direct manipulation over forms: edit inline, open things by default instead of click-to-reveal.
- Honest loading and empty states; no big blank area before content loads. Submitted inputs grey out.
- Action labels say the outcome ("make it 80", not "undo"). Status is legible at a glance and urgency is obvious.
- Direction and order carry meaning (who speaks to whom, approved vs rejected). Check the metaphor is readable.

**Motion**
- Smooth and small. Special effects (glow, shimmer) once, on what matters, not looping. No flicker at the end, no resize animation on tab switch.

**Copy**
- Short, plain, consistent casing and terms. No orphan words on their own line.
- UI copy stays in the product's language; don't translate it.

**Systemic**
- If a flaw would repeat on other pages, the fix belongs in the shared component or token, not the page. Say which.
- Boldness that risks the brand: flag it, and be ready to recommend reverting.

## 4. Project type

Adjust the emphasis, not the standards:
- **Marketing site**: parity with competitors, hero message and SEO, copy claims, no regression in production logic or tracking.
- **Dashboard or app**: information architecture and naming first, then component consistency and states.
- **Brand, game or visual work**: taste, feeling, fine detail, image fidelity and consistency of the visual world.

## 5. Stay in scope

- Review design and interaction. Don't critique business logic unless it causes a visible UI problem. Don't invent new concepts or features.
- Separate taste from defects. A mismatch with the project's own system is a defect; anything else is a suggestion.
- Skip a category when nothing is wrong in it.
- Honour a rule's scope. A rule marked for one component (e.g. "in a card") does not extend by analogy to other elements. If you suspect a spread, list it under "Needs a decision" as a question, not as a defect.
- Review the page, not the shell around it. Ignore global or ambient chrome (floating assistant, setup toasts, dev overlays, preview toggles) unless that is the review target.

## 6. Output

Lead with a one-line verdict: ship, ship after fixes, or rework.

Then findings by severity:
- **Fix before merge**: breaks the system, a state, or usability.
- **Should fix**: visible inconsistency or polish gap.
- **Nit**: optional taste.

Number the findings. Each is one or two lines: where (screenshot or selector), what's wrong, the concrete fix, and the project rule or token when one exists. Then:
- **Needs a decision**: choices the author or the team must make.
- **Same issue elsewhere**: other pages to sweep.
- **Not checked**: states, devices, or flows you couldn't reach.

Write in the reader's language, and in English for anything going into a PR. Short and direct. Criticise the work, not the person. Praise briefly when earned, then name the remaining nit.
