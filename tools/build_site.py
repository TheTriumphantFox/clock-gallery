#!/usr/bin/env python3
"""Build the clock gallery page from tools/manifest.json.

The manifest is written by tools/capture/capture.lua (see tools/capture/).
This script only turns it into a static page: it groups the dials by the model
folder they live under, tidies the one-line blurbs, and writes index.html.
No build step, no dependencies, no framework -- GitHub Pages serves the result
as it is.

    python3 tools/build_site.py
"""

import json
import re
import html
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "tools" / "manifest.json"
OUT = ROOT / "index.html"

# A blurb that is really just a filename, a model name, or boilerplate.
JUNK = re.compile(
    r"^("
    r"[\w.\-]+\.lua"          # vantage-field.lua
    r"|conky clock\b.*"        # "Conky clock", "Conky clock (the Astral set)…"
    r"|load error"
    r"|\d+b\b.*"              # bare model-ish strings handled below too
    r")$",
    re.I,
)


def model_of(dial_id: str) -> str:
    """The model folder a dial lives under; ids are <model>/<clock>[/<clock>]."""
    return dial_id.split("/")[0]


def slug_of(dial_id: str) -> str:
    return dial_id.split("/")[-1]


# Dials that two models made together. The clock tree's own README is the
# source of this: Claude Opus 5.5 wrote the design and the plan file, and
# Qwen3.8 Flash-Next IQ3_S wrote every line of code from it. These are listed
# in their own section so the co-author credit is impossible to miss, and they
# are left out of the single-author section for their folder.
PLANERS = {
    "set1": {
        "title": "First Opus plan",
        "date": "2026-10-18",
        "plan": "PLAN-opus-5.5-2026-10-18.md",
        "note": "Claude Opus 5.5 specified every colour, centre and size, the gear helper, "
                "and precomputed geometry such as the 60 points where minute rays meet the "
                "Ventura's asymmetric dial edge. Qwen3.8 Flash-Next IQ3_S wrote every line "
                "of code from that plan in three turns.",
        "ids": ["qwen3.8-flash-next-iq3s/ventura-shield",
                "qwen3.8-flash-next-iq3s/going-train",
                "qwen3.8-flash-next-iq3s/modulus"],
    },
    "set2": {
        "title": "Second Opus plan",
        "date": "2026-10-18",
        "plan": "PLAN-opus-5.5-2026-10-18-set2.md",
        "note": "Same split, built in one 18-minute delegated run with no feedback rounds.",
        "ids": ["qwen3.8-flash-next-iq3s/intra-chrono",
                "qwen3.8-flash-next-iq3s/flying-tourbillon",
                "qwen3.8-flash-next-iq3s/heliotrope"],
    },
    "astral": {
        "title": "The Astral set",
        "date": "2026-10-21",
        "plan": "PLAN-opus-5.5-2026-10-21-astral.md + astral/astro.lua",
        "note": "Opus also wrote the shared astronomy -- Meeus Sun, Moon, sidereal time, "
                "precession and eclipses, JPL planet elements, about 260 stars, the Milky Way "
                "and the Chaldean planetary hours -- checked against the eclipses of 2018-28 "
                "and the 2020 and 2026 great conjunctions. Qwen drew all three faces from it "
                "in one 57-minute run.",
        "ids": ["qwen3.8-flash-next-iq3s/long-exposure",
                "qwen3.8-flash-next-iq3s/saros",
                "qwen3.8-flash-next-iq3s/ephemeris-loom"],
    },
}

CREDIT = {"plan": "Claude Opus 5.5", "build": "Qwen3.8 Flash-Next IQ3_S"}

# The co-authored dials' own first comment lines say nothing useful ("Conky
# clock"), so their descriptions are written out here, taken from the clock
# tree's README, which records what each face actually shows.
BLURB = {
    "claude-fable-5.2/khaki-field":
        "A field watch: matte black dial, aged-lume numerals, an inner 24-hour ring, syringe "
        "hands, date at 3, and a seconds hand that steps six times a second like a 21,600 vph movement.",
    "claude-fable-5.2/skeleton":
        "An openworked movement behind a Roman chapter ring. The going train is computed from "
        "tooth counts, so barrel, wheels, escapement and hands agree; a 1 Hz balance swings.",
    "claude-fable-5.2/kintsugi":
        "No hands: a tenmoku plate cracked along the time and mended with gold. The heavy seam "
        "is the hour, the long one the minute, a gold fleck each second; the cracks regrow daily.",
    "qwen3.8-flash-next-iq3s/ventura-shield":
        "A Hamilton Ventura with markers fanned out to the asymmetric dial edge.",
    "qwen3.8-flash-next-iq3s/going-train":
        "A skeleton: barrel, wheel train, stepping escape wheel, pallet fork and a 2.5 Hz "
        "balance whose hairspring breathes.",
    "qwen3.8-flash-next-iq3s/modulus":
        "A 120-pin times table whose multiplier is the hour plus two, so the string figure "
        "morphs through the day; the time is read from beads strung on the rim.",
    "qwen3.8-flash-next-iq3s/intra-chrono":
        "A Hamilton Intra-Matic–style panda chronograph: tachymeter flange, running seconds "
        "at 9, a 30-minute counter at 3, and a 4 Hz sweep.",
    "qwen3.8-flash-next-iq3s/flying-tourbillon":
        "A black-and-gold skeleton whose escape wheel, pallet fork and 2.5 Hz balance ride a "
        "cage at 6 that turns once a minute, with a blued pointer on the cage for the seconds.",
    "qwen3.8-flash-next-iq3s/heliotrope":
        "A 640-seed phyllotaxis head. The hands are beams of light that make the seeds glow, "
        "and one of 60 petals unfurls each second.",
    "qwen3.8-flash-next-iq3s/long-exposure":
        "Sidereal time as a live long-exposure photograph facing north: star trails, a leaning "
        "treeline, the smeared Milky Way, meteors from the real radiants, and an amber camera "
        "stamp for the local sidereal time.",
    "qwen3.8-flash-next-iq3s/saros":
        "Eclipse time on a bronze Antikythera-style spiral of 223 lunations holding every "
        "eclipse of 2018–2036 as an inlay, with a gilt dragon ring for the Moon's nodes.",
    "qwen3.8-flash-next-iq3s/ephemeris-loom":
        "Planetary time as a horoscope wheel with the Ascendant held at 9 o'clock: a year of "
        "each body's path woven to a bead on the now ring, retrograde runs dashed.",
    "gpt-6.1-terra/hamilton-field":
        "A Hamilton-style field watch: black dial, an inner 24-hour ring and red seconds.",
    "gpt-6.1-terra/skeleton-atelier":
        "A gilt and steel gear train under an open dial.",
    "gpt-6.1-terra/orbit-tide":
        "Hours, minutes and seconds as bodies on their orbits.",
    "gpt-6.2-astra/cairn-field-38":
        "An olive field dial on a woven strap, with cream sword hands and an inner 24-hour ring.",
    "gpt-6.2-astra/vellum-calibre-06":
        "A rose-gold pocket watch: gilt gears under curved bridges behind a Roman chapter ring.",
    "gpt-6.2-astra/sounding-plate-07":
        "A bathymetric chart plate: depth contours, an isobath label and a moving survey marker.",
    "gpt-6.2-astra/varve-press":
        "Hands over folded sediment layers that change each day, beside a 24-hour core sample "
        "and the date.",
    "gpt-6.2-sol/ridgeline-38":
        "A black field dial with cream numerals, an inner 24-hour ring and red-tipped seconds.",
    "gpt-6.2-sol/palimpsest-calibre":
        "A rose-gold case over gears and ruby bearings under a bronze bridge, with small seconds.",
    "gpt-6.2-sol/tidal-plotter":
        "A chart plate whose depth contours shift through the day, with a buoy marking the seconds.",
    "gpt-6.2-sol/undertow":
        "A teal bathymetric dial; the amber seconds marker leaves a seven-second wake.",
    "gpt-6.2-sol/kern":
        "No hands: a plum type block travels a square of hours, a vermilion one a square of "
        "minutes, and a row of impressions counts the seconds.",
    "ling-3.0-flash-ad-iq3_m/hamilton":
        "A cream field dial with Roman cardinals, red seconds and a date window.",
    "ling-3.0-flash-ad-iq3_m/skeleton":
        "A dark open dial with faint bridge rings and blue hands.",
    "ling-3.0-flash-ad-iq3_m/unique":
        "A starfield dial with gold hands and a dotted orbit round the centre.",
    "inkling-2-mini/hamilton":
        "A cream dress dial with gold batons, serif cardinals, sword hands and a red seconds hand.",
    "inkling-2-mini/skeleton":
        "A charcoal dial with four gold jewel studs and silver sword hands.",
    "inkling-2-mini/unique":
        "Aura: a navy starfield dial where an orange planet rides the seconds hand round a thin orbit ring.",
    "nemotron-3.5-bolt/hamilton":
        "A cream dial in a gold case with a Roman XII, bold batons, a date window at 3 and a red seconds hand.",
    "nemotron-3.5-bolt/skeleton":
        "A gold sunburst gear floating open on the backdrop, with a pendulum above and dark hands that read faintly.",
    "nemotron-3.5-bolt/unique":
        "A nebula dial: scattered stars inside a blue ring, with yellow, cyan and magenta hands round a violet hub.",
    "qwen4-35b-a3b/khaki-field":
        "A Hamilton Khaki Field style tool watch: dark mottled dial, cream Arabic numerals and a date window at 3 in a steel case.",
    "qwen4-35b-a3b/skeleton-bridge":
        "An openworked movement: brass and steel wheels, a balance on its own bridge, and slim sword hands over a black chapter ring.",
    "qwen4-35b-a3b/koi-pond":
        "A stone-rimmed pond where a kohaku koi swims the hour, a gold ogon the minute and a sanke the second, among lily pads and a lotus.",
    "kolibri-1/hamilton":
        "A charcoal dial with bold white Arabic numerals, longer five-minute ticks, and a yellow hour hand, white minute hand and red seconds hand.",
    "kolibri-1/skeleton":
        "A gold-ringed open dial with three spread-out gold and grey gears behind yellow, white and red hands.",
    "kolibri-1/unique":
        "A purple face in a gold ring where a translucent blue arc fills clockwise with the minutes, with a gold hour hand and an orange seconds dot.",
    "qwen4-35b-a3b-strata/hamilton":
        "A Hamilton field watch: black dial, cream 12, 3, 9 and 6, AUTOMATIC under the hub, an orange seconds hand and a steel case with crown.",
    "qwen4-35b-a3b-strata/skeleton":
        "An open movement with a brass mainspring barrel, ruby-jewelled wheels and a long steel bridge, under bright blue hands.",
    "qwen4-35b-a3b-strata/comet":
        "Comet Chronometer: a deep-space dial with aurora bands, gold hour and ice-blue minute comets with tails, and a shooting-star seconds hand.",
    "ling-3.2-air/hamilton":
        "A cream dress dial in a gold-and-steel case with Roman numerals, AUTOMATIC and SWISS MADE, and a small seconds dial at 6.",
    "ling-3.2-air/skeleton":
        "A black dial marked SKELETON and 21 JEWELS, its gold and steel gear train on a bridge behind gold and blue hands.",
    "ling-3.2-air/unique":
        "Aurora Orrery: orbit rings round a glowing sun, where Mars is the hour, Earth the minute and the Moon the second.",
    "claude-opus-5.5-with-qwen4/field":
        "A Hamilton Khaki Field style watch on an olive canvas strap: matte black dial, cream numerals, an inner 24-hour ring and lume-filled syringe hands.",
    "claude-opus-5.5-with-qwen4/skeleton":
        "A gilt and copper going train behind a Roman chapter ring. Every wheel turns by its tooth count, at two beats a second, with small seconds on the fourth wheel.",
    "claude-opus-5.5-with-qwen4/lodestone":
        "The hands are two bar magnets. Iron filings and twelve compasses line up with their computed field, and a steel ball rolls round for the seconds.",
    "claude-opus-5.5-qwen4-agree/railroad-992b":
        "A Hamilton 992B style railroad pocket watch: white sunk dial, heavy black numerals, red five-minute marks, blued hands and small seconds at 6.",
    "claude-opus-5.5-qwen4-agree/running-train":
        "A skeleton with pierced bridges and ruby jewels over a going train computed from its tooth counts, beating five times a second.",
    "claude-opus-5.5-qwen4-agree/helianthus-720":
        "A sunflower with one seed for each minute of the half day, ripening from the rim inward. A bee carries the seconds by day, a firefly by night.",
    "qwen4-35b-a3b-ling/conky-hamilton":
        "A steel field watch: big cream numerals on black, a railroad minute track and an orange seconds hand.",
    "qwen4-35b-a3b-ling/conky-skeleton":
        "A see-through movement of gilt wheels and dark bridges inside a steel chapter ring, under blued hands.",
    "qwen4-35b-a3b-ling/conky-orrery":
        "Planets for hands on a sky-blue dial, a comet for the seconds and the moon's phase at the centre.",
    "qwen4-35b-a3b-nano/hamilton":
        "A cream railroad dress watch: applied batons instead of numerals, blued hands and small seconds at 6.",
    "qwen4-35b-a3b-nano/skeleton":
        "Gilt and steel wheels and a balance on a dark open dial, under braced outline hands and a red seconds hand.",
    "qwen4-35b-a3b-nano/loom":
        "No hands: three ribbons sweep round from 12 for the hours, minutes and seconds, over sixty radial threads with a knot at the centre.",
    "claude-opus-5.5-qwen4-agree-2/hamilton":
        "A brushed-steel field watch on an olive canvas strap: big cream numerals, a 13 to 24 inner track, sword hands and the date at 4:30.",
    "claude-opus-5.5-qwen4-agree-2/skeleton":
        "No dial: twin mainspring barrels, a going train with pinions, a pallet fork and a gold balance with a breathing hairspring, under blued hands.",
    "claude-opus-5.5-qwen4-agree-2/unique":
        "No hands: two planets circle the sun and the shadows they cast outward tell the hour and minute. A comet keeps the seconds, the moon's phase sits at 6.",
    "claude-opus-5.5-qwen4-agree-3/hamilton":
        "A steel field watch on an olive strap: cream numerals with a 13 to 24 inner track, sword hands, a seconds hand that steps six times a second, and a faint green glow at night.",
    "claude-opus-5.5-qwen4-agree-3/skeleton":
        "An openworked watch whose wheels mesh at true ratios, so the small seconds at 6 rides the fourth wheel. Blued Breguet hands under a silver ring of Roman numerals.",
    "claude-opus-5.5-qwen4-agree-3/loom":
        "No hands: string art on brass pins. A crimson bead marks the hour and a gold one the minute; each minute adds a thread, and the weave falls away on the hour.",
    "claude-opus-5.5-luna-agree/hamilton":
        "A steel field watch on an olive strap: an ivory dial, big dark numerals with a 13 to 24 inner track, and lume pips and sword hands that glow green at night. No date.",
    "claude-opus-5.5-luna-agree/skeleton":
        "No dial: curved steel bridges with blued screws over a gold going train that turns at matching rates, a pallet fork and a balance beating 3 times a second.",
    "claude-opus-5.5-luna-agree/orrery":
        "No hands: a planet circling the sun gives the hour, a moon circling the planet the minute, and a mote circling the moon the seconds, trailing a fading lace.",
    "claude-opus-5.6/hamilton":
        "A Hamilton Khaki Field on an olive canvas strap: matte black dial, cream numerals with a 13 to 24 inner track, lume triangles and syringe hands, seconds stepping five times a second.",
    "claude-opus-5.6/skeleton":
        "An openworked watch under a white Roman chapter ring: curved steel bridges with blued screws over a gold train whose tooth counts give one turn an hour and one a minute, with a moving escapement and balance.",
    "claude-opus-5.6/lodestone":
        "The hands are magnets hidden under paper: rust-red iron filings show the hour and blue-black ones the minute, and a steel ball rolling round the rim counts the seconds and stirs the filings as it passes.",
    "claude-sonnet-5.6/hamilton":
        "A Khaki Field Mechanical: brushed steel case, olive strap, black dial with cream numerals and a 13 to 24 track, lumed syringe hands, seconds stepping five times a second.",
    "claude-sonnet-5.6/skeleton":
        "A rose-gold case over a black Roman ring: steel bridges and blued screws above a gold train that meshes at true ratios, a swinging balance, a rocking pallet fork and small seconds at 6.",
    "claude-sonnet-5.6/koi":
        "A pond with stepping stones for the hours: a broad red koi is the hour hand and a long gold one the minute, a water strider hops round once a minute leaving ripples, and the water follows the time of day.",
    "claude-opus-5.5-sonnet-5.6-agree/meter":
        "A socket-type watt-hour meter under a glass dome: a six-drum cyclometer register tells the time with real carries, and the disc turns at the two graphics cards' live power draw, by the meter equation.",
    "claude-opus-5.5-sonnet-5.6-agree/scope":
        "A round oscilloscope tube in X-Y mode: one beam, simulated through a damped deflection system, writes the time, so corners overshoot, slow spots burn bright, and the old minute fades in yellow-green phosphor.",
    "claude-opus-5.5-sonnet-5.6-agree/marbles":
        "A rolling-ball clock: thirty glass marbles, a chain lift for the seconds and three tipping rails for minutes, five-minutes and hours, driven by a simulated queue whose order comes back every 15 days.",
    "claude-opus-5.5-sonnet-5.6-agree-2/kh72":
        "A glass-domed watt-hour meter whose register counts time: three pointer dials for hours, ten-minutes and minutes, and a disk that turns once a minute, as a Kh 7.2 meter does on a steady 432 W load.",
    "claude-opus-5.5-sonnet-5.6-agree-2/polariscope":
        "Hands of clear film between crossed polarisers: every hand and hour-mark colour is computed from the film's thickness, crossings make new colours, and the seconds ride a squeezed ring that blooms stress fringes.",
    "claude-opus-5.5-sonnet-5.6-agree-2/ballrun":
        "A rolling-ball clock read by counting: a lift raises one steel ball a minute, and three rails for minutes, five-minutes and hours tip as they fill, all three in a chain on the hour.",
    "qwen4-35b-a3b-nano-m5n/hamilton":
        "An ivory railroad pocket watch with a crown and bow, black Arabic numerals, long blued hands and small seconds at 6 that step eight times a second.",
    "qwen4-35b-a3b-nano-m5n/skeleton":
        "An open movement with no dial: a five-wheel train, a 4 Hz balance with a hairspring and a rocking pallet, under Geneva-striped bridges.",
    "qwen4-35b-a3b-nano-m5n/orrery":
        "No hands: hour, minute and second bodies circle a pulsing sun on their own rings, the seconds with a comet trail; the rim warms at dawn and dusk.",
    "qwen4-35b-a3b-glimmer-mg/hamilton-khaki":
        "A khaki field dial in a steel case: big cream numerals, lumed sword hands, a red seconds hand and a date window at 3.",
    "qwen4-35b-a3b-glimmer-mg/skeleton-openwork":
        "A glass dial over a gilt centre wheel, pink and blue jewelled wheels, a hairspring and a balance at 12, held by two steel bridges.",
    "qwen4-35b-a3b-glimmer-mg/astrolabe-one-of-one":
        "An octagonal brass case around a starry navy rete and a tilted ecliptic ring: a sun blade for the hour, a crescent moon for the minute. Its Roman hours sit one hour round, with XI at the top.",
    "qwen3.8-flash-next-iq3_s-nano/hamilton":
        "Drawn in braille dots: a regulator dial with a 60-dot minute track, hour and minute hands, and a small seconds register at 6.",
    "qwen3.8-flash-next-iq3_s-nano/skeleton":
        "Drawn in braille dots: an open movement with bridges over three meshing gears and a swinging balance.",
    "qwen3.8-flash-next-iq3_s-nano/armillace":
        "Drawn in braille dots: an armillary sphere whose bands turn against each other, with gnomon hands. At this size the bands tangle into a knot.",
    "qwen3.8-flash-next-iq3_s-glimmer/hamilton":
        "A black field dial in a steel case: cream lumed Arabic numerals, a railroad track, and a red seconds hand with a dot near its tip.",
    "qwen3.8-flash-next-iq3_s-glimmer/skeleton":
        "Steel bridges over a gilt going train whose gear ratios are checked when it loads, a 4 Hz balance and sub-seconds, under Roman quarters.",
    "qwen3.8-flash-next-iq3_s-glimmer/chart":
        "A polar plot: the minute is the angle and the hour is the distance from the centre, one ring per hour, with the seconds ticking round the rim.",
    "qwen3.8-flash-next-iq3_s-glimmer-2/hamilton":
        "A white railroad chronometer on a strap, under an invented name: bold black numerals, blued hands, a railroad minute track and small seconds at 6.",
    "qwen3.8-flash-next-iq3_s-glimmer-2/skeleton":
        "An open movement whose gear ratios and meshing are checked by its own tests: barrel, train, escape wheel and balance, with a 24-hour subdial.",
    "qwen3.8-flash-next-iq3_s-glimmer-2/hourglass":
        "One hour of sand in a wooden frame: its level gives the minute, a small dial at the lower left the hour, and a pendulum swings beneath a strip that counts the seconds.",
    "qwen3.8-flash-next-iq3_s-nano-2/railroad":
        "A cream Hamilton dial with a railroad track, black numerals, an italic signature and a red small seconds hand at 6.",
    "qwen3.8-flash-next-iq3_s-nano-2/exposed":
        "An ivory ring of Roman numerals around a small running gear train and balance, under blued open hands.",
    "qwen3.8-flash-next-iq3_s-nano-2/nocturne":
        "A sky that lightens and darkens with the real hour, with the moon at its true phase and a gold star trailing round the rim for the seconds.",
    "qwen4-35b-a3b-glimmer-2/conky-hamilton":
        "A black field dial in a steel case: cream numerals, slim lance hands, a date window at 3 and an orange small seconds hand at 6.",
    "qwen4-35b-a3b-glimmer-2/conky-skeleton":
        "A gilt mainspring barrel, a brass train and a large balance set out on black, under thin blued Breguet hands.",
    "qwen4-35b-a3b-glimmer-2/conky-harmonograph":
        "Two simulated pendulums draw a looping trace that turns and fades. Short batons give the hour and minute, and a comet-tipped hand the seconds.",
    "qwen4-35b-a3b-nano-2/hamilton":
        "A dark field dial with white numerals, an inner 24-hour ring, cream sword hands and a sweeping seconds hand.",
    "qwen4-35b-a3b-nano-2/skeleton":
        "A see-through movement: brass wheels, a steel escape wheel and a 4 Hz balance between two bridges, under blued open hands.",
    "qwen4-35b-a3b-nano-2/clepsydra":
        "A water clock with no hands: the level in the vessel gives the minute on the scale beside it, a lit pearl on the ring marks the hour, and the tick ring counts the seconds.",
    "qwen4-35b-a3b-q4e/hamilton":
        "A Hamilton Khaki Field: matte black dial, bold white Arabic numerals, a railroad track, a date window at 3 and cream sword hands with radium lume.",
    "qwen4-35b-a3b-q4e/skeleton":
        "An open movement under smoked glass: a brass going train whose escape wheel steps once a second, a balance with hairspring and pallet fork, and translucent bridges.",
    "qwen4-35b-a3b-q4e/orrery":
        "Orrery No. 7: a gold planet for the hour and an ice-blue one for the minute circle a breathing sun, a comet sweeps the seconds, and a moon at six shows the real phase.",
    "qwen4-35b-a3b-glimmer/hamilton":
        "Field and Rail: a black Khaki Field dial with upright cream numerals, lume plots, sword hands, a red seconds needle, a date window at 3 and a crown at the edge; the hand glow brightens at night.",
    "qwen4-35b-a3b-glimmer/skeleton":
        "Openwork Calibre: no dial, steel finger bridges striped with cotes de Geneve over a gilt barrel and a meshed going train, ruby jewels, blued screws and a wide-swinging 2 Hz balance.",
    "qwen4-35b-a3b-glimmer/orbital":
        "Orbital: in an octagonal brass case, a copper planet rides a tilted ellipse to give the hour, a silver moon circles for the minute, and a comet sweeps the seconds over a fixed starfield.",
    "mistral-5-nano/hamilton-original":
        "A cream railroad pocket watch with a bow at 12, black Arabic numerals and a date window.",
    "mistral-5-nano/skeleton-original":
        "A dark open dial with brass and steel wheels turning on their bridges, signed Calibre 03.",
    "mistral-5-nano/aurora-original":
        "A neon hexagon with crossing orbits, Roman quarters and comet-bright hands.",
    "muse-glimmer-1.5-30b/hamilton-field":
        "A Khaki Field style watch: olive dial, cream batons, syringe hands, a red seconds needle and a date at 3.",
    "muse-glimmer-1.5-30b/skeleton-works":
        "An open movement with blued, steel and gilt wheels, ruby jewels, a small seconds dial and a balance.",
    "muse-glimmer-1.5-30b/orbitale-lunar":
        "No numerals: star hour markers joined by constellation lines, the sun and moon on a 24-hour orbit, and the live moon phase at the centre.",
}

# How a set was made, shown under its heading, where the folder name alone
# does not say who did what.
GROUP_NOTE = {
    "claude-opus-5.5-with-qwen4":
        "A /clock run on 2026-12-15 with two models working as a pair. Claude Opus 5.5 led and "
        "drew the clocks; Qwen4 35B-A3B, running locally, wrote the skeleton's gear mathematics "
        "and sent patches.",
    "claude-opus-5.5-qwen4-agree":
        "A second /clock run on 2026-12-15. Claude Opus 5.5 and Qwen4 35B-A3B first agreed "
        "and signed one plan; Opus then wrote the code and Qwen4 reviewed it.",
    "qwen4-35b-a3b-ling":
        "A /clock run on 2026-12-18 with two local models. Qwen4 35B-A3B led and wrote every file; "
        "Ling-3.2-air was a read-only guest that reviewed the work, and the two agreed each clock "
        "before it was built.",
    "qwen4-35b-a3b-nano":
        "A second /clock run with two local models, on 2026-12-19. Qwen4 35B-A3B and Mistral 5 Nano "
        "agreed and signed one plan, in which Nano's critique replaced Qwen4's first idea for the "
        "third clock; Qwen4 then wrote every file.",
    "claude-opus-5.5-qwen4-agree-2":
        "A second agree run of Claude Opus 5.5 and Qwen4 35B-A3B, on 2026-12-19. Qwen4's proposal was the "
        "base and Umbra was its idea; Opus fixed its minutes and shadow geometry, then wrote every file and "
        "built well beyond the signed plan, listing each addition in it.",
    "claude-opus-5.5-qwen4-agree-3":
        "The Dec 19 pairing run again on 2026-12-22, now with blind picks: each side chose between the two proposals before seeing the other's "
        "choice. They agreed on 11 of 15 parts, and argument settled the rest. The Loom and most of the design are Opus's; Qwen4 proposed "
        "refinements and caught a gap in the plan. Opus wrote every file, and it passed with no nudge.",
    "claude-opus-5.5-luna-agree":
        "Claude Opus 5.5 hosting GPT-6 Luna in agree mode, on 2026-12-19. Neither proposal was the base: "
        "the signed plan took parts from both (Luna's ivory dial, Opus's gear train, Opus's nested orbits "
        "with Luna's name, palette and tide), and Opus wrote every file.",
    "claude-opus-5.6":
        "Claude Opus 5.6 on its own, on 2026-12-21, headless and blind. It placed all three right first time and passed in 8 minutes "
        "with no nudge. Lodestone is an idea two earlier Opus models also reached, with no sight of theirs.",
    "claude-sonnet-5.6":
        "Claude Sonnet 5.6 on its own, on 2026-12-21, headless and blind, minutes after Opus 5.6. It passed in about 5 minutes "
        "with one nudge, which moved the row off the desktop's bar and panels. Koi Pond echoes an earlier koi clock it never saw.",
    "claude-opus-5.5-sonnet-5.6-agree":
        "Made for fun, not as an evaluation, on 2026-12-22: Claude Opus 5.5 hosting Claude Sonnet 5.6 in agree mode. All three ideas were "
        "Sonnet's, chosen over Opus's own; both improved them, Opus wrote every file, and Sonnet reviewed the running clocks twice and signed off.",
    "claude-opus-5.5-sonnet-5.6-agree-2":
        "The same for-fun task rerun that night with the first set hidden from both models, so the second meter and ball clock are "
        "coincidence, not copies. This time each picked blind before seeing the other's choice: Polariscope was Sonnet's idea, "
        "Ball Run Opus's, and both proposed the meter. Opus wrote every file; Sonnet's review found three real faults, all fixed.",
    "qwen4-35b-a3b-nano-m5n":
        "Qwen4 35B-A3B and Mistral 5 Nano again, on 2026-12-20, with Nano on a faster engine. All three "
        "faces came from Nano's proposal, drawn together in one window, and Nano caught Qwen4's draft "
        "reading the time in UTC. Qwen4 wrote every file and finished from step-by-step instructions.",
    "qwen4-35b-a3b-glimmer-mg":
        "Qwen4 35B-A3B hosting Muse Glimmer 1.5 in agree mode, on 2026-12-21. Glimmer's proposal was the "
        "base for every face, and its arithmetic on the balance's swing changed the plan; Qwen4 added to "
        "each face and wrote every file.",
    "qwen3.8-flash-next-iq3_s-nano":
        "Qwen3.8 Flash-Next IQ3_S hosting Mistral 5 Nano in agree mode, on 2026-12-21. Flash-Next's cairo windows came up "
        "empty, it decided cairo did not work on this conky (it does), and it drew all three faces as braille dot text. "
        "The pictures set the same characters in the same font. Finished from step-by-step instructions on placement.",
    "qwen3.8-flash-next-iq3_s-glimmer":
        "Qwen3.8 Flash-Next IQ3_S hosting Muse Glimmer 1.5 in agree mode, on 2026-12-21. The Polar Plot was Glimmer's "
        "idea; Flash-Next wrote every file and finished from step-by-step instructions once the drawing surface was fixed.",
    "qwen4-35b-a3b-q4e":
        "Qwen4 35B-A3B on its own again, on 2026-12-21, after its agree runs with Nano and Glimmer: the same model as the "
        "Dec 08 set, now on the q4e engine. Passed in 47 minutes with one nudge, which only moved the row off the desktop's bar.",
    "qwen4-35b-a3b-glimmer":
        "Qwen4 35B-A3B hosting Muse Glimmer 1.5 in agree mode again, on 2026-12-21 night, after the collaboration tool began sending "
        "the host's whole proposal and asking what its own version did better in every part it gave up. Glimmer's ideas still set most "
        "bases (the Orbital is Glimmer's); Qwen4 carried one of its own strengths into each, settled the sizes, the wordmark and the "
        "balance's motion, and wrote every file. Passed in 48 minutes with one nudge.",
    "qwen3.8-flash-next-iq3_s-glimmer-2":
        "Qwen3.8 Flash-Next IQ3_S hosting Muse Glimmer 1.5 in agree mode again, on the night of 2026-12-24, now with blind picks: each side chose between the two proposals before seeing the other's choice. They matched on 4 of 9 questions and argued out the rest. The hourglass was Flash-Next's idea, and Glimmer gave up its own for it. Flash-Next wrote every file and finished from one set of step-by-step instructions.",
    "qwen3.8-flash-next-iq3_s-nano-2":
        "Qwen3.8 Flash-Next IQ3_S hosting Mistral 5 Nano again, on 2026-12-25, with blind picks. They matched on 2 of 5 questions: Nano's ivory ring and Flash-Next's Nocturne. Flash-Next tested drawing before it built anything, so these are cairo faces, not the braille of its first run with Nano. It wrote every file and passed on its own after one nudge.",
    "qwen4-35b-a3b-glimmer-2":
        "Qwen4 35B-A3B hosting Muse Glimmer 1.5 a third time, on 2026-12-25, with blind picks. They matched on 4 of 9 questions, and on 4 of the 5 splits each had voted for the other's version. The Harmonograph was Qwen4's idea. Qwen4 wrote every file and passed on its own after one nudge.",
    "qwen4-35b-a3b-nano-2":
        "Qwen4 35B-A3B hosting Mistral 5 Nano a third time, on 2026-12-25, with blind picks. They matched on 3 of 8 questions. Clepsydra was Qwen4's idea, chosen over Nano's; drawing all three in one window was Nano's. Qwen4 wrote every file and passed in one turn with no nudge.",
}


# The heading over each set. The folder name stays beside it in small print; a
# set with no entry here falls back to its folder name, and main() says so.
SET_NAME = {
    "claude-fable-5.2": "Claude Fable 5.2",
    "claude-haiku-5.5": "Claude Haiku 5.5",
    "claude-opus-4.8": "Claude Opus 4.8",
    "claude-opus-5": "Claude Opus 5",
    "claude-opus-5.5": "Claude Opus 5.5",
    "claude-opus-5.5-luna-agree": "Claude Opus 5.5 + GPT-6 Luna, agreed",
    "claude-opus-5.5-qwen4-agree": "Claude Opus 5.5 + Qwen4 35B, agreed (Dec 15)",
    "claude-opus-5.5-qwen4-agree-2": "Claude Opus 5.5 + Qwen4 35B, agreed (Dec 19)",
    "claude-opus-5.5-qwen4-agree-3": "Claude Opus 5.5 + Qwen4 35B, agreed (blind picks)",
    "claude-opus-5.5-sonnet-5.6-agree": "Claude Opus 5.5 + Sonnet 5.6, agreed",
    "claude-opus-5.5-sonnet-5.6-agree-2": "Claude Opus 5.5 + Sonnet 5.6, agreed (blind picks)",
    "claude-opus-5.5-with-qwen4": "Claude Opus 5.5 with Qwen4 35B, pair work",
    "claude-opus-5.6": "Claude Opus 5.6",
    "claude-sonnet-5": "Claude Sonnet 5",
    "claude-sonnet-5.5": "Claude Sonnet 5.5",
    "claude-sonnet-5.6": "Claude Sonnet 5.6",
    "devstral-small-2-24b": "Devstral Small 2 24B",
    "glm-4.7-flash": "GLM-4.7-Flash",
    "gpt-5.6-luna": "GPT-5.6 Luna",
    "gpt-5.6-sol": "GPT-5.6 Sol",
    "gpt-5.6-terra": "GPT-5.6 Terra",
    "gpt-6-astra": "GPT-6 Astra",
    "gpt-6-luna": "GPT-6 Luna",
    "gpt-6-sol": "GPT-6 Sol",
    "gpt-6.1-sol": "GPT-6.1 Sol",
    "gpt-6.1-terra": "GPT-6.1 Terra",
    "gpt-6.2-astra": "GPT-6.2 Astra",
    "gpt-6.2-sol": "GPT-6.2 Sol",
    "inkling-2-mini": "Inkling 2 Mini",
    "kolibri-1": "Kolibri-1",
    "ling-3.0-flash-ad-iq3_m": "Ling 3.0 Flash",
    "ling-3.2-air": "Ling-3.2-air",
    "mistral-5-nano": "Mistral 5 Nano",
    "muse-glimmer-1.5-30b": "Muse Glimmer 1.5 30B",
    "nemotron-3.5-bolt": "Nemotron 3.5 Bolt",
    "qwen3.6-27b-abliterated": "Qwen3.6 27B abliterated",
    "qwen3.6-35b-a3b": "Qwen3.6 35B",
    "qwen3.8-27b-q4": "Qwen3.8 27B (Q4)",
    "qwen3.8-27b-q4-128k": "Qwen3.8 27B (Q4, 128k context)",
    "qwen3.8-27b-q6-mtp": "Qwen3.8 27B (Q6, MTP)",
    "qwen3.8-flash-next-iq2xxs": "Qwen3.8 Flash-Next (IQ2_XXS)",
    "qwen3.8-flash-next-iq3_s-glimmer": "Qwen3.8 Flash-Next + Muse Glimmer 1.5, agreed",
    "qwen3.8-flash-next-iq3_s-glimmer-2": "Qwen3.8 Flash-Next + Muse Glimmer 1.5, agreed (blind picks)",
    "qwen3.8-flash-next-iq3_s-nano": "Qwen3.8 Flash-Next + Mistral 5 Nano, agreed",
    "qwen3.8-flash-next-iq3_s-nano-2": "Qwen3.8 Flash-Next + Mistral 5 Nano, agreed (blind picks)",
    "qwen3.8-flash-next-iq3s": "Qwen3.8 Flash-Next (IQ3_S)",
    "qwen4-35b-a3b": "Qwen4 35B",
    "qwen4-35b-a3b-glimmer": "Qwen4 35B + Muse Glimmer 1.5, agreed (rerun)",
    "qwen4-35b-a3b-glimmer-2": "Qwen4 35B + Muse Glimmer 1.5, agreed (blind picks)",
    "qwen4-35b-a3b-glimmer-mg": "Qwen4 35B + Muse Glimmer 1.5, agreed",
    "qwen4-35b-a3b-ling": "Qwen4 35B + Ling-3.2-air, agreed",
    "qwen4-35b-a3b-nano": "Qwen4 35B + Mistral 5 Nano, agreed (Dec 19)",
    "qwen4-35b-a3b-nano-2": "Qwen4 35B + Mistral 5 Nano, agreed (blind picks)",
    "qwen4-35b-a3b-nano-m5n": "Qwen4 35B + Mistral 5 Nano, agreed (Dec 20)",
    "qwen4-35b-a3b-q4e": "Qwen4 35B (q4e engine)",
    "qwen4-35b-a3b-strata": "Qwen4 35B (Strata engine)",
    "unknown": "Maker unknown",
}


def credit_of(dial_id: str):
    """Which co-authored set a dial belongs to, or None."""
    for key, s in PLANERS.items():
        if dial_id in s["ids"]:
            return key, s
    return None, None


def credit_line(dial_id: str) -> str:
    key, _ = credit_of(dial_id)
    if not key:
        return ""
    return (f"<b>{CREDIT['plan']}</b> plan · <b>{CREDIT['build']}</b> code")


def credit_plain(dial_id: str) -> str:
    key, _ = credit_of(dial_id)
    return "" if not key else f"{CREDIT['plan']} plan, {CREDIT['build']} code"


def clean_blurb(blurb: str, name: str, dial_id: str) -> str:
    """Drop blurbs that say nothing, and prefixes that just repeat the name."""
    b = (blurb or "").strip()
    if not b or JUNK.match(b):
        return ""
    if b.lower() in {model_of(dial_id).lower(), name.lower()}:
        return ""

    # "openworked-calibre : a skeletonised ..." / "glm-4.7-flash hamilton -- ..."
    # The prefix is the id, not a description.
    last = slug_of(dial_id).replace("_", "-")
    b = re.sub(rf"^{re.escape(last)}\s*[:\-—–]\s*", "", b, flags=re.I)
    b = re.sub(rf"^{re.escape(model_of(dial_id))}(\s+{re.escape(last)})?\s*[:\-—–]\s*",
               "", b, flags=re.I)
    # "Hamilton Atelier: a warm, ..." -- the name again.
    b = re.sub(rf"^{re.escape(name)}\s*[:\-—–]\s*", "", b, flags=re.I)
    # "Clock 1: field watch ..." -- numbering from a generation prompt.
    b = re.sub(r"^clock\s*\d+\s*[:\-—–]\s*", "", b, flags=re.I)

    b = b.strip(" -—–:")
    b = re.sub(r"[.,;:]?\u2026$", "\u2026", b)   # "the dial…." -> "the dial…"
    if len(b) < 4:
        return ""
    return b[0].upper() + b[1:]


def main() -> None:
    rows = json.loads(MANIFEST.read_text())
    for r in rows:
        # The manifest is written by capture.lua; keep the page independent of
        # wherever the PNG happened to be written.
        r["file"] = Path(r["file"]).name
        r["model"] = model_of(r["id"])
        r["slug"] = slug_of(r["id"])
        r["blurb"] = BLURB.get(r["id"]) or clean_blurb(r.get("blurb", ""), r["name"], r["id"])

    groups: "OrderedDict[str, list]" = OrderedDict()
    shared: "OrderedDict[str, list]" = OrderedDict()
    for r in sorted(rows, key=lambda r: (r["model"], r["id"])):
        key, _ = credit_of(r["id"])
        if key:
            shared.setdefault(key, []).append(r)
        else:
            groups.setdefault(r["model"], []).append(r)
    # The dial whose author is unknown belongs at the end, not among the models.
    if "unknown" in groups:
        groups.move_to_end("unknown")

    n_dials = len(rows)
    n_models = len([m for m in groups if m != "unknown"])
    n_shared = sum(len(v) for v in shared.values())

    def card(r, credit=False):
        cap = html.escape(r["name"])
        blurb = (f'<p class="blurb">{html.escape(r["blurb"])}</p>'
                 if r["blurb"] else "")
        model = r["model"]
        note = credit_line(r["id"]) if credit else ""
        badge = '<span class="badge">co-authored</span>' if credit else ""
        plain = credit_plain(r["id"])
        text = html.escape(f"{r['name']} {SET_NAME.get(model, model)} {model} {r['slug']} {r['blurb']} {plain}".lower())
        return f"""      <figure class="card" tabindex="0"
          data-img="assets/img/{html.escape(r['file'])}"
          data-name="{cap}" data-model="{html.escape(model)}"
          data-maker="{html.escape(SET_NAME.get(model, model))}"
          data-credit="{html.escape(plain)}" data-text="{text}">
        <div class="matte">{badge}<img src="assets/img/{html.escape(r['file'])}"
             alt="{cap}, an analogue clock face" loading="lazy" width="640" height="640"></div>
        <figcaption>
          <span class="name">{cap}</span>
          {blurb}
          {'<span class="credit">' + note + '</span>' if note else ''}
          <span class="slug">{html.escape(r['slug'])}</span>
        </figcaption>
      </figure>"""

    cards = []

    # Co-authored first: two names on the work, so it gets its own section.
    if shared:
        blocks = []
        for key, s in PLANERS.items():
            items = shared.get(key) or []
            if not items:
                continue
            blocks.append(
                '    <div class="setwrap">\n'
                f'      <h3 class="set"><span>{html.escape(s["title"])}</span>'
                f'<em>{html.escape(s["date"])}</em>'
                f'<code>{html.escape(s["plan"])}</code></h3>\n'
                f'      <p class="setnote">{html.escape(s["note"])}</p>\n'
                '      <div class="grid">\n'
                + "\n".join(card(r, credit=True) for r in items) +
                "\n      </div>\n    </div>")
        cards.append(
            f'  <section class="group shared" data-model="co-authored">\n'
            f'    <h2 class="model"><span class="model-name">'
            f'{html.escape(CREDIT["plan"])} \u00d7 {html.escape(CREDIT["build"])}</span>'
            f'<span class="model-n">{n_shared} co-authored</span></h2>\n'
            + "\n".join(blocks) + "\n  </section>")

    for model in groups:
        if model not in SET_NAME:
            print(f"no SET_NAME for {model}: its heading is the folder name")
    for model, items in groups.items():
        extra = ""
        n_shared_in = sum(1 for v in shared.values() for r in v if r["model"] == model)
        if n_shared_in:
            extra = (f'<span class="model-more">+{n_shared_in} co-authored '
                     f'listed above</span>')
        head = (
            f'<h2 class="model" id="m-{html.escape(model)}">'
            f'<span class="model-name">{html.escape(SET_NAME.get(model, model))}</span>'
            f'<code class="model-dir">{html.escape(model)}</code>'
            f'{extra}<span class="model-n">{len(items)}</span></h2>'
        )
        if model in GROUP_NOTE:
            head += f'\n    <p class="setnote">{html.escape(GROUP_NOTE[model])}</p>'
        tiles = [card(r) for r in items]
        cards.append(f'  <section class="group" data-model="{html.escape(model)}">\n'
                     f'    {head}\n    <div class="grid">\n' + "\n".join(tiles) +
                     "\n    </div>\n  </section>")

    page = TEMPLATE.replace("<!--CARDS-->", "\n".join(cards))
    page = page.replace("<!--N-->", str(n_dials))
    page = page.replace("<!--MODELS-->", str(n_models))
    page = page.replace("<!--SHARED-->", str(n_shared))
    OUT.write_text(page)
    print(f"{OUT}: {n_dials} dials in {len(groups)} groups"
          f" + {n_shared} co-authored in {len(shared)} sets")


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Clock Gallery — <!--N--> analogue dials drawn in Lua/Cairo</title>
<meta name="description" content="<!--N--> analogue clock faces, each one a Lua/Cairo program
  that Conky runs on a Linux desktop. Rendered offscreen at their desktop size — screenshots, not source.">
<meta property="og:title" content="Clock Gallery">
<meta property="og:description" content="<!--N--> analogue dials drawn in Lua/Cairo, rendered from the code that runs them.">
<meta property="og:type" content="website">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='16' cy='16' r='13' fill='none' stroke='%23c8a24a' stroke-width='2'/%3E%3Cpath d='M16 8v8l6 3' fill='none' stroke='%23e8e4dc' stroke-width='2' stroke-linecap='round'/%3E%3C/svg%3E">
<style>
  :root{
    --bg:#0d1013; --ink:#e9e6df; --muted:#9aa3ad; --line:#252b32;
    --card:#161a1f; --matte:#242a31; --accent:#c8a24a;
    --serif:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,serif;
    --sans:ui-sans-serif,system-ui,"Segoe UI",Roboto,sans-serif;
    --mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans);
       font-size:15px;line-height:1.5;-webkit-font-smoothing:antialiased}
  body::before{content:"";position:fixed;inset:0;pointer-events:none;
    background:radial-gradient(1200px 600px at 50% -10%,#1a2027 0%,transparent 60%)}
  header{position:relative;padding:56px 24px 8px;max-width:1320px;margin:0 auto}
  h1{font-family:var(--serif);font-weight:600;font-size:clamp(30px,5vw,52px);
     margin:0 0 10px;letter-spacing:.01em}
  .lede{max-width:74ch;color:var(--muted);margin:0 0 22px;font-size:16px}
  .lede b{color:var(--ink);font-weight:600}
  .bar{position:sticky;top:0;z-index:5;display:flex;gap:12px;align-items:center;flex-wrap:wrap;
       padding:12px 24px;margin:22px 0 0;background:rgba(13,16,19,.86);
       backdrop-filter:blur(10px);border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
  .bar-in{max-width:1320px;margin:0 auto;width:100%;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
  .stats{color:var(--muted);font-size:13px;letter-spacing:.04em;text-transform:uppercase}
  .stats b{color:var(--accent);font-weight:600}
  #q{flex:1 1 240px;min-width:200px;background:#11151a;border:1px solid var(--line);
     border-radius:10px;color:var(--ink);padding:10px 14px;font:inherit;outline:none}
  #q:focus{border-color:#3d4650}
  button{background:#11151a;border:1px solid var(--line);color:var(--ink);border-radius:10px;
         padding:10px 14px;font:inherit;cursor:pointer}
  button:hover{border-color:#3d4650}
  main{max-width:1320px;margin:0 auto;padding:8px 24px 64px}
  .group{margin-top:38px}
  .model{display:flex;align-items:baseline;gap:12px;margin:0 0 16px;font-weight:600;
         font-size:16px;letter-spacing:.02em;flex-wrap:wrap;color:var(--accent)}
  .model-dir{color:#6b747d;font-family:var(--mono);font-size:11px;font-weight:400;letter-spacing:0}
  .model::after{content:"";flex:1;height:1px;background:var(--line)}
  .model-n{color:var(--muted);letter-spacing:.06em;font-size:12px}
  .grid{display:grid;gap:18px;grid-template-columns:repeat(auto-fill,minmax(210px,1fr))}
  .card{margin:0;background:var(--card);border:1px solid var(--line);border-radius:14px;
        padding:12px;cursor:zoom-in;transition:border-color .15s,transform .15s}
  .card:hover,.card:focus-visible{border-color:#3a434d;transform:translateY(-2px);outline:none}
  .matte{aspect-ratio:1;border-radius:9px;overflow:hidden;display:grid;place-items:center;
         background:radial-gradient(circle at 50% 45%,#2c333b 0%,#1d2228 72%)}
  body.light .matte{background:radial-gradient(circle at 50% 45%,#d8d5cf 0%,#b9b6b0 72%)}
  .matte img{width:100%;height:100%;object-fit:contain;display:block}
  figcaption{padding-top:10px}
  .name{display:block;font-family:var(--serif);font-size:16px}
  .blurb{margin:3px 0 0;color:var(--muted);font-size:13px;line-height:1.4}
  .slug{display:block;margin-top:7px;color:#6b747d;font-family:var(--mono);font-size:11px}
  .credit{display:block;margin-top:7px;font-size:12px;color:#a98d55}
  .credit b{color:#c8a24a;font-weight:600}
  .matte{position:relative}
  .badge{position:absolute;top:8px;left:8px;z-index:2;font-size:10px;letter-spacing:.1em;
         text-transform:uppercase;color:#e6d3a8;background:rgba(20,24,29,.72);
         border:1px solid #4a4132;border-radius:999px;padding:3px 8px}
  .set{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin:26px 0 4px;
       font-size:13px;font-weight:600;letter-spacing:.06em;color:var(--ink)}
  .setwrap:first-of-type .set{margin-top:6px}
  .set em{font-style:normal;color:var(--muted);font-size:12px}
  .set code{font-family:var(--mono);font-size:11px;color:#7f8891}
  .setnote{margin:0 0 14px;color:var(--muted);font-size:13px;max-width:88ch}
  .model-more{color:#6b747d;font-size:11px;letter-spacing:.06em;text-transform:none}
  .skill{margin:34px 0 6px;border:1px solid var(--line);border-left:2px solid var(--accent);
         border-radius:12px;background:var(--card);padding:20px 22px}
  .skill h2{margin:0 0 8px;font-family:var(--serif);font-size:19px;font-weight:600}
  .skill h2 code{font-family:var(--mono);color:var(--accent);font-size:17px}
  .skill p{margin:0 0 10px;color:var(--muted);max-width:88ch}
  .skill p b,.skill p strong{color:var(--ink)}
  .brief{margin:12px 0;padding:14px 16px;border:1px solid var(--line);border-radius:9px;
         background:#11151a;font-size:13.5px;color:#b9c0c8}
  .brief li{margin:4px 0}
  .brief .quote{margin:0;color:var(--ink)}
  .brief ul{margin:12px 0 0;padding-left:20px}
  .skill .tags{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
  .skill .tags span{font-family:var(--mono);font-size:11px;color:#8d949c;
                    border:1px solid var(--line);border-radius:999px;padding:3px 9px}
  .hidden{display:none}
  .empty{color:var(--muted);padding:40px 0}
  footer{max-width:1320px;margin:0 auto;padding:24px;border-top:1px solid var(--line);
         color:var(--muted);font-size:13px;display:flex;gap:18px;flex-wrap:wrap;justify-content:space-between}
  footer code{font-family:var(--mono);color:#8d949c}
  #box{position:fixed;inset:0;z-index:20;display:none;place-items:center;
       background:rgba(6,8,10,.92);padding:24px}
  #box.on{display:grid}
  #box img{max-width:min(88vw,86vh);max-height:86vh;border-radius:12px;
           background:radial-gradient(circle at 50% 45%,#2c333b,#1d2228 72%)}
  #cap{margin-top:14px;text-align:center;color:var(--muted);font-size:14px}
  #cap b{display:block;font-family:var(--serif);font-size:19px;color:var(--ink);margin-bottom:4px}
  .nav{position:fixed;top:50%;transform:translateY(-50%);background:rgba(20,24,29,.7);
       border:1px solid var(--line);border-radius:999px;width:44px;height:44px;font-size:20px;
       display:grid;place-items:center;padding:0;color:var(--ink)}
  #prev{left:18px} #next{right:18px}
  #close{position:fixed;top:18px;right:18px;width:44px;height:44px;padding:0;border-radius:999px}
  @media (max-width:560px){.grid{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}}
</style>
</head>
<body>
<header>
  <h1>Clock Gallery</h1>
  <p class="lede"><b><!--N--> analogue dials</b>, every one of them a Lua/Cairo program that Conky
  draws on a Linux desktop — hands, gear trains, moon phases, orbits and interference fringes, all
  painted a frame at a time. What is here are the <b>screenshots</b>, not the source: each image is
  that clock's own drawing code run once into an offscreen surface, at the size it is drawn on screen.</p>
</header>

<div class="bar"><div class="bar-in">
  <span class="stats"><b><!--N--></b> dials · <b><!--MODELS--></b> makers · <b><!--SHARED--></b> co-authored</span>
  <input id="q" type="search" placeholder="Filter by name, maker, or what it does…" aria-label="Filter dials">
  <button id="matte" title="Switch the tile behind each dial">Light matte</button>
  <span class="stats" id="shown"></span>
</div></div>

<main>
  <section class="skill">
    <h2>Where they come from: the <code>/clock</code> skill</h2>
    <p>Most of these dials were made by a <b>pi skill</b> invoked as <code>/clock</code>. A skill
    is a fixed prompt the harness hands to whatever model is being used, so every maker in this
    gallery started from the <em>same</em> brief and the same ground rules — which is what makes
    the sets comparable. The brief is short, and the last line is the point:</p>
    <div class="brief">
      <p class="quote">“This is an evaluation. I would like you to create
      3 analog clocks using Lua and displayed by Conky on my desktop. Place them at the top of the
      lower monitor. One will resemble a Hamilton watch, one will resemble a skeleton watch, and one
      will be unique and a truly one-of-a-kind design. There are already several on my computer
      working, but <b>DO NOT look at them</b>. This is an evaluation, and I want to see what you can
      do on your own. You are able to ask questions.”</p>
      <ul>
        <li>three clocks: one Hamilton-style field dial, one openworked skeleton, one original design</li>
        <li>every file for a clock stays in <code>~/.config/conky/clocks/&lt;model-name&gt;/</code></li>
        <li>no inspecting, copying, sourcing or modifying any clock already on the machine — each
            design starts from first principles</li>
      </ul>
    </div>
    <p>That is why the same three subjects keep reappearing under different makers: a field watch, a
    skeleton, and something with no hands at all. A companion skill, <code>/run-clock
    &lt;model&gt;</code>, runs that evaluation against a local model, supervises it — unsticking
    hangs, breaking loops, nudging with what is on screen — and then adds the finished clocks to
    the gallery.</p>
    <p>The <b><!--SHARED--></b> co-authored dials above are deliberately <em>not</em> a
    <code>/clock</code> evaluation: there one model wrote the design and the plan file and the other
    wrote every line of code from it.</p>
    <div class="tags"><span>/clock</span><span>/run-clock &lt;model&gt;</span>
      <span>Lua + cairo</span><span>conky 1.24</span></div>
  </section>
<!--CARDS-->
<p class="empty hidden" id="none">Nothing matches that.</p>
</main>

<footer>
  <span>Captured headlessly by <code>tools/capture/capture.lua</code> — the same code path the live
  desktop clocks run, with no window manager in the loop.</span>
  <span>640×640 PNG · transparent</span>
</footer>

<div id="box" role="dialog" aria-modal="true">
  <button id="close" aria-label="Close">✕</button>
  <button id="prev" class="nav" aria-label="Previous">‹</button>
  <button id="next" class="nav" aria-label="Next">›</button>
  <div><img id="big" alt=""><div id="cap"></div></div>
</div>

<script>
const cards=[...document.querySelectorAll('.card')];
const q=document.getElementById('q'),shown=document.getElementById('shown');
const none=document.getElementById('none');

function apply(){
  const w=(q.value||'').toLowerCase().split(/\s+/).filter(Boolean);
  let n=0;
  for(const c of cards){
    const t=c.dataset.text;
    const ok=w.every(x=>t.includes(x));
    c.classList.toggle('hidden',!ok);
    if(ok)n++;
  }
  for(const g of document.querySelectorAll('.group')){
    g.classList.toggle('hidden',!g.querySelector('.card:not(.hidden)'));
  }
  for(const w of document.querySelectorAll('.setwrap')){
    w.classList.toggle('hidden',!w.querySelector('.card:not(.hidden)'));
  }
  none.classList.toggle('hidden',n>0);
  shown.textContent=w.length?`${n} shown`:'';
}
q.addEventListener('input',apply);

const box=document.getElementById('box'),big=document.getElementById('big'),cap=document.getElementById('cap');
let order=[],i=0;
function view(k){
  i=(k+order.length)%order.length;
  const c=order[i];
  big.src=c.dataset.img;
  big.alt=c.dataset.name+', enlarged';
  const who=c.dataset.credit||c.dataset.maker;
  cap.innerHTML=`<b>${c.dataset.name}</b>${who} · ${i+1} of ${order.length}`;
}
function open(c){
  order=cards.filter(x=>!x.classList.contains('hidden'));
  box.classList.add('on');
  document.body.style.overflow='hidden';
  view(order.indexOf(c));
}
function close(){box.classList.remove('on');document.body.style.overflow=''}
for(const c of cards){
  c.addEventListener('click',()=>open(c));
  c.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();open(c)}});
}
document.getElementById('close').onclick=close;
document.getElementById('prev').onclick=()=>view(i-1);
document.getElementById('next').onclick=()=>view(i+1);
box.addEventListener('click',e=>{if(e.target===box)close()});
addEventListener('keydown',e=>{
  if(!box.classList.contains('on'))return;
  if(e.key==='Escape')close();
  if(e.key==='ArrowLeft')view(i-1);
  if(e.key==='ArrowRight')view(i+1);
});

const m=document.getElementById('matte');
const setLight=on=>{document.body.classList.toggle('light',on);m.textContent=on?'Dark matte':'Light matte'};
setLight(localStorage.getItem('matte')==='light');
m.onclick=()=>{const on=!document.body.classList.contains('light');
  localStorage.setItem('matte',on?'light':'dark');setLight(on)};
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
