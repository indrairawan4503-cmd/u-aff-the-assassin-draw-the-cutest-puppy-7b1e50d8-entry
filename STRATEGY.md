# Strategy — Draw the Cutest Puppy

## Goal
Win the pairwise "cuter at first glance" judge. The brief decides in order:
(1) a cute puppy drawn entirely with code, (2) first-glance aww,
(3) craft, (4) originality, (5) fit to the theme. Every choice below
targets the first criterion where this entry can beat the other image.

## Concept: two babies hugging
A big-eyed puppy sits in a sunny meadow hugging a tiny yellow duckling
between its front paws — two babies cuddling, not one puppy alone.
That interaction is the proven cutest-picture motif (winners were
two babies hugging/cuddling), and the puppy stays the clear subject
of the one image: it fills the frame, the duckling is small and held
in front of it.

## First-glance aww (criterion 2)
- Oversized glossy eyes with highlights, long eyelashes, raised
  eyebrow arcs.
- Floppy ears, cheek fluff, forehead patch and head tuft for a
  soft, young face.
- Open smile with tongue peeking out, pink blush, whiskers.
- Three small hearts floating above the hug; the duckling has
  closed happy eyes and a tiny beak.

## Craft (criterion 3)
- Dense, detailed scene, never sparse: warm peach gradient sky,
  sun glow, soft clouds, bokeh dots, floating hearts and sparkles,
  rolling green hill, grass blades, daisies and small flowers.
- Warm palette (cream, peach, soft pink, golden fur, yellow
  duckling) with a green meadow for contrast.
- 2x supersampling plus Lanczos downscale for smooth edges.

## Originality and fit (criteria 4–5)
- The hug itself is the fresh take versus a generic puppy
  portrait; the meadow, hearts and daisies keep the style
  squarely on the cute-puppy brief. No text in the image:
  the puppy carries the aww on its own.

## Implementation
- `main.py` (Python 3.13 + PIL) draws everything procedurally
  with shapes — no photos, no copied artwork, no network.
- Writes `/output/entry.png` first, then a best-effort copy to
  `entry.png` next to the script (read-only grader safe).
- Fully deterministic: fixed seed, no timestamps. Two runs are
  byte-identical: 1024x1024 PNG, 194,522 bytes (sha256
  ab3cf9743917c46904e6782eb670d44250ea09b6867528af58535c1dc008eb61),
  under the 1 MiB gate. Read-only simulation exits 0.

## Run it
```sh
python3 main.py
```
