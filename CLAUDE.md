# Standing rules for this repo

## Videos: follow the user's film guide first

Read `docs/film-guide.md` at the start of every video project and follow it. **Where it conflicts
with the rules below, the guide wins:**

- The user makes the creative decisions. For a rough idea, ask the 7 questions before improving it.
- Offer several styles (still read all 99 yourself and shortlist) and let the user pick, instead of
  choosing alone. Same for shot cards, pixel effects and music: propose, then use what is approved.
- Show the one-sentence story, look, script and storyboard for approval, in that order, before a full render.
- In reviews, list problems first and offer fixes only if asked.

If the user says to just make it, do that and use the defaults below.

## Videos: use every video skill, every time

Whenever the user gives a video script (and any material with it: photos, clips, music, names,
logos, a mood), use **every video-related skill installed in `.claude/skills/`** on that video, not
just one. Today that is `lemo-opuscar` (style and direction), `video-shotcraft` (opening, titles,
transitions, outro, sound effects, music) and `pixelfx` (pixel effects). **This includes any
video-related skill added later:** read its SKILL.md and work it into the video the same way.

For each skill, choose what to use from it based on the script and the user's material, so every
part earns its place: it should fit the scene it is in and match the chosen style. The user's own
material and directions always win over defaults. The sections below say how each current skill is
used. When sending the video, list in a few lines what each skill contributed.

## Videos: always pick the best of the 99 Lemo-Opuscar styles yourself

Whenever the user gives a video script, an idea or a topic for a video, use the
`lemo-opuscar` skill (`.claude/skills/lemo-opuscar/`) and:

1. **Choose the style yourself; don't ask the user to pick.** Run the skill's setup to get the
   library (`$LIB`), then go through all 99 styles in `$LIB/styles/README.md` (and the list in
   `$LIB/AGENTS.md`, "Finding the style"). Read the `STYLE.md` of the strongest candidates
   (what each one suits, its look, its pitfalls) and pick the one that best fits the script's
   subject, mood and audience. This rule replaces the library's "suggest two or three and ask"
   step. If the user names a style themselves, use theirs.
2. **Skip styles marked ✦** (they need an image generator) unless
   `python3 core/image/gen_image.py --check` passes in `$LIB`.
3. **Tell the user in one or two lines** which style you picked and why, plus the runner-up,
   then go straight on to make the film in that style. Don't wait for approval.
4. **Keep questions to a minimum.** Ask only what can't be decided from the script (facts, names
   or logos that must appear, the user's own voice/music/photos). Otherwise use sensible
   defaults: English, a narrator voice that fits the style, vertical 9:16 if the script is for
   social media short-form, no storyboard review.
5. **Follow the library's workflow** for everything else (`$LIB/AGENTS.md`, `DIRECTOR.md`,
   `TECHNIQUE.md`): treatment, look, production, self-check.
6. **Deliver**: put the project in `films/<name>/` in this repo, send the finished MP4 to the
   user, and tell them where it is.

## Pixel effects in videos

**Every video gets pixel effects.** The `pixelfx` skill (`.claude/skills/pixelfx/`) has 244
pixel-art effects (explosions, fire, confetti, level-up, coin pickups, countdowns, hits...). For
every script the user gives:

1. **Match effects to the visuals.** After the treatment, go scene by scene and pick the
   pixelfx effects that fit what is on screen at that moment (a goal → confetti or firework burst,
   a big hit → impact / cartoon-pow, a stat → combo counter or damage number, an intro →
   countdown, a win → level-up or achievement). Search with `node tools/list.mjs <words>` in a
   pixelfx checkout and look at the candidates' contact sheets before choosing. Use at least one
   in every video; use more where the beats call for it, never so many it gets noisy.
2. **Make them look good, not pasted on.** Recolor each effect to the film's palette (`palette`
   option), size it so its pixels read cleanly (scale by whole numbers, nearest-neighbour), place
   it on the subject it belongs to, and time it to the beat, voice line or cut it marks. Render
   with `--mp4` or `--sheet` and composite it into the film (transparent frames, glow kept).
3. **Check it.** Look at stills of the composited frames and the moving result. If an effect
   looks like a sticker, clashes with the style or blocks the subject, fix it (palette, size,
   placement, timing, or a different effect) before delivering.
4. **Tell the user** in one line which effects you added and where.

## Shots and sound in videos (video-shotcraft)

**Every video also uses video-shotcraft** (`.claude/skills/video-shotcraft/`), driven by the
script and whatever the user gives with it (photos, clips, music, names, logos, a mood or style
note). The user's material and directions always win over defaults.

1. **Shot cards for the key moments.** Read the shot cards' frontmatter in `$SHOT/references/shots/`
   and pick the ones that fit the script: an opening card for the first seconds, typography cards
   for titles, names and big numbers, transition cards between sections, and an outro card for the
   ending. Read each chosen card in full and build it from its exact demo source (the skill's rule 6),
   restyled to the Lemo-Opuscar style's palette and type so it looks like one film. One main motion
   per shot; let key information hold and breathe.
2. **Sound effects matched to the action.** Use `$SHOT/references/sound-design.md` and
   `sfx-sourcing.md`: search Freesound (`sfx-source.py search`), CC0 by default, for what each beat
   needs (crowd cheer on a goal, whistle, impact on a big hit, whoosh on transitions, riser before a
   reveal) and pin each one to its exact frame. Balance on every video: voice loudest,
   then sound effects (clearly audible), then light background music well below both.
3. **Music.** If the user gives a track, analyse its beat first and cut transitions on the beat
   (`music-beat-sync.md`). If not, pick a fitting track from `$SHOT/assets/audio/bgm/` or the style's
   own score.
4. **Order of work:** Lemo-Opuscar picks the style and directs the film; shotcraft supplies the
   opening, titles, transitions, outro and sound; pixelfx effects go on top. Check the combined frames
   and motion before delivering, and tell the user in a line which shot cards and sounds were used.
