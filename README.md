# Clock Gallery

184 analogue clock faces, each one a Lua/Cairo program that
[Conky](https://github.com/brndnmtthws/conky) draws on a Linux desktop. This
site is the **screenshots only** — the clock source lives elsewhere and is not
published here.

Every image is the clock's own drawing code run once into an offscreen cairo
surface: same code path, same vector artwork, same size as it is drawn on
screen, with no window manager, compositor or screen capture in the loop. That
is why the hands, gears and moon phases come out crisp rather than as a
photograph of a monitor.

- 184 dials, 56 makers, one page
- 9 of them **co-authored** — Claude Opus 5.5 planned them, Qwen3.8 Flash-Next IQ3_S wrote the
  code — given their own section and a credit line on every card
- a section on the **`/clock` skill** that produced most of them
- 640×640 transparent PNGs in `assets/img/`
- filter, lightbox, and a light/dark matte behind each dial
- no framework, no build step, no external requests — GitHub Pages serves the
  files as they are

## The `/clock` skill

Most of these dials come from a [pi](https://pi.dev) skill invoked as `/clock`: a fixed
prompt handed to whatever model is being used, so every maker starts from the same brief —
three original analogue clocks in Lua for Conky, one Hamilton-style, one openworked skeleton,
one genuinely one-of-a-kind, each kept in its own `~/.config/conky/clocks/<model-name>/`
directory, and with an explicit instruction not to look at any clock already on the machine.
That is why the same three subjects keep reappearing across makers. A companion skill,
`/run-clock <model>`, runs the evaluation against a local model, supervises it, and adds the
finished clocks to the gallery.

## Co-authored dials

Nine dials are not evaluations. Claude Opus 5.5 wrote the design and the plan file — colours,
centres, sizes, gear helpers, precomputed geometry, and for the Astral set the shared astronomy
module — and Qwen3.8 Flash-Next IQ3_S wrote every line of code from it. They are listed in their
own section at the top of the page, in three sets, with the plan file named beside each set:
`PLAN-opus-5.5-2026-10-18.md`, `PLAN-opus-5.5-2026-10-18-set2.md` and
`PLAN-opus-5.5-2026-10-21-astral.md`. The credit data lives in `PLANERS` in
`tools/build_site.py`.

## Two models on one `/clock` run

Two sets from 2026-12-15 are `/clock` runs that Claude Opus 5.5 did together with Qwen4 35B-A3B,
a local model. In `claude-opus-5.5-with-qwen4` they worked as a pair: Opus led and drew the
clocks, Qwen4 wrote the skeleton's gear mathematics and sent patches. In
`claude-opus-5.5-qwen4-agree` they signed one plan first, then Opus wrote the code and Qwen4
reviewed it. Each counts as its own maker, and the note under its heading (`GROUP_NOTE` in
`tools/build_site.py`) says who did what. The heading itself comes from `SET_NAME` there; add a
line for each new set.

The agreed pairing was run again on 2026-12-19 and 2026-12-22 (`claude-opus-5.5-qwen4-agree-2` and
`-3`). In the last one each model picked between the two proposals blind, before seeing the
other's choice.

Four more agreed runs with blind picks, all between local models, followed on 2026-12-24 and
2026-12-25: Qwen3.8 Flash-Next and Qwen4 35B-A3B each hosted Muse Glimmer 1.5 and Mistral 5 Nano
(the folders ending in `-glimmer-2` and `-nano-2`). The host wrote every file, and all four
one-of-a-kind clocks were the host's idea.

## Made for fun

`claude-opus-5.5-sonnet-5.6-agree` (2026-12-22) is not a `/clock` run: Claude Opus 5.5 and
Claude Sonnet 5.6 were asked for three clocks unlike anything already here, agreed one plan
(all three ideas Sonnet's), and Opus built them, with Sonnet reviewing the running clocks.
The watt-hour meter's disc turns at the desktop's real GPU power draw; the scope's beam and the
marble machine are simulated rather than drawn.

`claude-opus-5.5-sonnet-5.6-agree-2` is the same task run again that night with the first set
hidden from both models and with blind picks: each chose between the ideas before seeing the
other's choice. Polariscope was Sonnet's idea, Ball Run Opus's, and both proposed a meter.

## The dials

The tree they come from is organised by the model that wrote each clock, and
the page keeps that grouping: each section is one maker, and the small
monospace line under a caption is the dial's folder name. Recurring subjects
across makers — a Hamilton-style field dial, an openworked skeleton, an
orrery with no hands — are easy to compare side by side.

## Regenerating the images

Needs the clock tree locally (default `~/.config/conky/clocks`) and a conky
built with Lua + cairo:

```sh
CAP_OUT=assets/img CAP_META=tools/manifest.json conky -c tools/capture/capture.conf
python3 tools/build_site.py
```

`tools/capture/capture.lua` asks the clock tree's own loader for every dial it
can discover, draws each one into an image surface, and writes
`tools/manifest.json` (id, name, one-line description, filename).
`tools/build_site.py` turns that manifest into `index.html`.

Options: `CLOCK_DIR` (clock tree), `CAP_SIZE` (canvas in px, default 640),
`CAP_IDS` (file of ids, one per line), `CAP_ONLY` (substring filter).

## Layout

    index.html              the gallery
    assets/img/*.png        one 640×640 render per dial
    tools/capture/          headless capture, run through conky
    tools/build_site.py     manifest -> index.html
    tools/manifest.json     the metadata the page is built from
