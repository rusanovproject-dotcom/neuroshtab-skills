# Acid Editorial Collage

> Acid-neon exposé collage — torn newsprint, typewriter body, a black-and-white cutout hero, and one screaming green accent.

**Mood:** loud · investigative · raw · editorial · punchy · street

A debunking, exposé-style infotainment collage. It reads like a street-pasted investigation: torn newspaper, a black-and-white cutout figure, marker arrows scrawled over the top, and one acid neon-green that does all the shouting. The whole thing should feel hand-built and a little dangerous — but never cluttered. The air is part of the design.

---

## Palette

The palette is sampled from real pixels (K-means), not picked by eye. The dominant-by-area colors are the backgrounds; the rare saturated one is the signature accent.

| Role | Hex | Share | Use |
|------|-----|-------|-----|
| bg (ink) | `#141414` | ~46% | Background of dark slides |
| bg-light (paper) | `#E8E7E3` | ~38% | Background of light slides |
| muted (concrete) | `#A1A19F` | ~17% | Newsprint fills, halftone midtones |
| shadow | `#5A5959` | ~9% | Soft shadow under cutouts and cards |
| **accent (acid green)** | `#C6F250` | ~7% | **The signature** — highlights, marks, CTA plates |
| surface (kraft) | `#D6C9B1` | ~3% | Taped paper scraps, info cards |
| accent-secondary (orange) | `#E8732A` | ~1.5% | The reversal/alarm accent — used sparingly |

The two accents have jobs. **Green is the brand** — it appears on almost every slide and holds the set together. **Orange is the alarm** — it shows up on the "turn" slide where the myth gets struck through, and almost nowhere else. Don't dilute orange by using it everywhere.

---

## Typography

| Role | Class | Treatment | Candidates |
|------|-------|-----------|------------|
| Headline | heavy condensed display | UPPERCASE, often filled or highlighted with neon green | Impact · Anton · Druk |
| Body | monospace / typewriter | sentence case; key words lit with a neon highlight | Courier · Courier Prime · Space Mono |
| Annotation | handwritten marker | mixed case, scrawled | Permanent Marker · Caveat |

Only the type *class* is read from the raster — exact families are a hypothesis. The combination is the point: a brutal condensed headline, a typewritten body that feels like a leaked document, and marker scrawls that feel hand-added after the fact.

---

## Composition — and the rule of air

**Format:** 4:5 (also reads at 3:4). Layered collage, not a strict grid. One focal block per slide.

The single most important discipline here is **air**. This style *looks* maximalist but it is not — its power comes from restraint:

- **One hero per frame.** A single cutout figure or one central object carries the meaning.
- **3–4 accent elements max.** Headline + hero + 1–2 marker devices. That's it.
- **30–40% of the frame stays empty.** The emptiness is not "unfinished" — it's where the eye rests, and it's what makes the neon hit.
- **The device list is a palette, not a checklist.** Tape, police-tape, torn edges, halftone, arrows, stamps — pick 3–4 per frame *for the meaning of that frame*. Using all of them at once breaks the style.

If in doubt, remove rather than add.

---

## Carousel grammar

A carousel holds together because the **signature is constant** and feels alive because the **axes vary**. Six slide roles:

| # | Role | Background | Accent | Density | Text treatment |
|---|------|-----------|--------|---------|----------------|
| 1 | Hook | dark newsprint grey | green | dense | huge filled headline owning the whole frame |
| 2 | Problem / myth | light paper | green | balanced | myth stated; 2–3 key words lit with neon highlight |
| 3 | Turn / reality | black | **orange** | dense | white condensed headline + orange strikethrough over the myth |
| 4 | Proof | split / lighter | green | balanced | checkmarks ✓ on a taped info card |
| 5 | Takeaway | light paper | green | balanced | neon highlight + one large pointed question |
| 6 | CTA | dark + neon brush | green | balanced | CTA plate |

**Constant signature (never changes):** acid neon-green `#C6F250` · typewriter body · torn newspaper + grain + halftone · handwritten marker arrows · black-and-white cutout hero.

**Variable axes (change across slides):** background dark ↔ light · accent green ↔ orange · density · text emphasis (neon highlight ↔ orange strikethrough ↔ checkmarks).

The narrative arc rides the axes: dark hook → light problem → black orange-alarm turn → proof → light takeaway → dark CTA. That swing of background and accent is what keeps six slides from feeling like six copies.

---

## How to generate in this style

### Prompt core (for an image-gen model)

Feed the `image_gen_dna` block as the spine of the prompt, then add the role for the specific slide:

> photo-collage, acid neon-green accent, torn newspaper collage, black-and-white cutout hero with a rough outline, halftone and film grain, handwritten marker arrows, taped kraft scraps, hard contrast editorial light, raw exposé energy — one hero off-center, 30–40% of the frame empty.
> **Negative:** smooth corporate gradients, clean vector flat illustration, pastel palettes, more than one hero, frame crammed edge to edge, every device at once.

### Text in code, not in pixels

AI-generated text is unreliable, so for any slide where the words must be sharp, use **workflow C**: generate the background and hero, mask the hero as a cutout, composite it onto a code-rendered background, and render the headline / body / highlights **in code** using the palette and type classes above. The neon highlight is a colored band behind the word; the myth strikethrough is an orange rule; checkmarks are drawn, not generated.

For an unreal hero, plain **workflow A** (clean generation) is enough. To keep a *real* face intact, **workflow B** passes the photo as a reference (`-r`) so the figure is preserved rather than reinvented.

---

*Example extracted style — a demonstration of the format. The source is a generalized exposé-style educational carousel, not tied to any real account or person. Fonts are hypotheses; the palette is pixel-sampled.*
