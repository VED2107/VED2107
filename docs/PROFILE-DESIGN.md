# VED.EXE: Somewhere Between Code & Summer

How the profile is designed, built and kept honest.

## The idea

The profile is one day in one room. A summer afternoon in a small bedroom: a beige CRT,
a wind chime, a cat on the windowsill, a countryside line outside with a two-car train.
As you scroll, the sky strips walk the sun across the page: morning (intro), afternoon
(work), golden hour (side quests), evening (tools) and night (contact). In light mode the
hero room also turns from afternoon to golden hour to night and back over about 90
seconds. Dark mode opens on the same room at night.

Directions considered and set aside:
- **Contact sheet**: projects as frames on a roll of 35 mm film. It was strong for the
  work but thin on personality. Its best part survives as the project prints, which carry
  orange film date stamps with real release dates.
- **Local line**: the README as a railway timetable, with sections as stations. It was
  charming, but it needed lots of small text inside images. The train survives.

## Details worth knowing

- The monitor reads `VED.EXE / V26.12 SUMMER BUILD / READY.`. At night it reads `STILL HERE.`
- The cassette in the walkman is labelled AMR. The notebook has a benzene ring (AMR) and an
  import graph with one red cycle (Atlas). The CD on the corkboard is NOVA, the paper plane
  on the shelf is SwiftDrop, and the hex S on the monitor is the SNOWBROS sticker.
- The postcard on the corkboard is Rani ki Vav, the stepwell in Patan.
- The clock says 4:40 in the afternoon and 11:50 at night.
- The date stamps on the prints are real dates: AMR's latest push, Atlas v0.4.0,
  NOVA 0.3.0 and SwiftDrop 1.1.0.
- There's a note for source readers at the top of the README and inside each room SVG.

## Palette

Warm ivory `#F5EBDD`, faded sky `#A8C9D8`, sunset peach `#F2A477`, butter `#F5D68B`,
forest `#496653`, dusty red `#BC6250`, vintage navy `#26384A`, warm charcoal `#302B29`.
Each time of day has its own sky set in `SKIES` inside the script.

## How it is built

```sh
python scripts/build_art.py            # draws assets/*.svg (standard library only)
python -m unittest discover -s tests   # safety and determinism checks
python scripts/capture_shots.py        # optional: refresh art/shots/*.jpg from the live sites
```

- Edit the script, never the SVGs. The output is deterministic.
- GitHub shows SVGs inside an `<img>` sandbox: no scripts and no web fonts. Text in the art
  uses a hand-made 5x7 pixel font. All real text lives in the Markdown, so it stays
  selectable, translatable and readable by screen readers.
- Animation is CSS inside the SVG: clouds, the train, the cursor, curtains, the wind chime,
  dust in the sunbeam, and the day cycle. `prefers-reduced-motion` stops all of it. Every
  animated element has a resting state that looks right on its own.
- Light and dark mode use `<picture>` with `prefers-color-scheme`, which GitHub maps to
  the reader's theme.
- Screenshots are embedded as JPEG data, so each print is one self-contained file.
- No GitHub Actions, no stats cards and no third-party image services. Nothing to break
  at 3 a.m.

## Rules for content

- Every claim must match the project's own README or live site.
- Research predictions are hypotheses, never medical claims. Unfinished builds are never
  called releases.
- Credit collaborators. AMR Drug Repurposing was built with Kush Patel and Aryan Modi.
- Private repositories and client details stay private: describe them, don't link them.
