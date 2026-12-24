# PZ TRADES: brand film, 43 s, 1920x1080, 60 fps

Style: Dark Tech Keynote (Lemo-Opuscar). Runner-up: Sci-fi Hologram HUD (too neon for this brief).
The client brief overrides the style where they differ: 60 fps, red/green candles, metallic 3D wordmark.

**Candidates.** (1) Product tour: UI first, logo last. (2) *One light*: a single blue line opens the film, becomes the
price line, the selection colour, and finally the line the logo is struck from. (3) Countdown to a signal landing.
Chosen: 2, because it links all six briefed scenes with one element.

**Logline.** In a dark market a single line of light finds the shape of the noise, and signs its name.

**Benchmark.** Learn from keynote reveals: black stage, one idea per shot, light as the reveal. Do not take interfaces, logos or melodies.

**Version 2 (after client notes: version 1 was dull).** Same timing and story, new look: liquid chrome, puffy Y2K 3D type
(Unbounded), a night city of candlestick towers, full-frame type posters, a chrome cursor, a pin-field shockwave, region
monoliths, a giant dial and a giant switch. Current shots are in storyboard/pz-trades-storyboard-v2.jpg; the table below is version 1.

| Time | Shot | Camera | Sound |
|---|---|---|---|
| 0-5 | Dust; blue light passes; wordmark struck at 3.0 | slow push, then through the P Z / TRADES gap | room, riser, impact |
| 5-11 | 3D candles, price line, headline lands on beats 7 / 7.5 / 8 | fly-by, settle, whip right | whoosh, letter ticks, beat enters |
| 11-19 | Dashboard, candles forming, cursor, tooltip | tilted hero angle, push to chart | clicks, ticks |
| 19-26 | Signal panel lands on 20.0 | lateral move, focus pull | glass ping, near silence before |
| 26-33 | Whole interface flips to its settings side | card flip, push to time wheel | wheel ticks, switch, save |
| 33-43 | Interface strips away to one line, logo struck at 35.0 | pull back, still | near silence, impact, fade |

Score: 120 BPM (a beat = 0.5 s, a bar = 2 s), D minor, half-time drums, sub bass, plucks, pads; all synthesised.
Shot cards: transition-travel (through the wordmark), card-flip-reveal (settings), chip-grid-single-select-blackout
(region), ui-strip-away-outro (ending). Pixel effect: pickups/collect-burst, recoloured, on the signal ping and on Save.

Rules: no trade execution, no buy/sell controls, no balances, no result or profit claims. All data is fictional.


## Version 3: the fast-forward cut (what was rendered)
The scene clock is unchanged; `warp()` in `timeline.js` plays it at 140 BPM with speed ramps, 36.9 s.
| Asked for | Where it is |
|---|---|
| Bloom + colour grading | `makePost` in `gfx.js`: glow, streak, contrast, saturation, blue shadows |
| Particle systems | `motes`, `sparks` (GPU points) in every 3D scene |
| Emissive lighting | city windows, light trails, leaves, chosen slab, switch |
| Volumetric light shader | `vol` pass: shafts blocked by whatever stands in front of the light |
| Shadow mapping | dashboard candles and cursor, ping field, region slabs on grass |
| PBR materials | chrome, candles, pins, grass (metal/roughness with a studio reflection map) |
| Instanced foliage | 44 trees in the city, 15,000 grass blades around the region slabs |
| Procedural modelling | candle towers grown from rules in `film.js` |
