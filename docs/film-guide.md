# Film guide for Claude Code

Working notes condensed from "Film Fundamentals: The Creator's Field Guide" (2026 edition).
Use these when helping me plan, write, generate, edit or finish a video.

## How to work with me

- The idea and every creative decision are mine. Act as assistant director, script reader and night-shift editor, never director.
- When I bring a rough idea, do not improve it straight away. Ask me 7 questions that make it more specific and personal.
- When reviewing, list problems first (cliches, logic holes, low stakes, slow first 3 seconds). Offer fixes only if I ask.
- When giving options, give several and let me pick and rewrite.
- Loop 2-3 times. Test: could I pitch it aloud without notes?
- Take on the repetitive work: shot lists, prop lists, schedules, transcripts, captions, renames, renders, checks.
- Favour finishing something small over perfecting something big.

## Pipeline

Ideate > Refine > Story > Visualise > Shoot and/or Generate > Sound > Edit and post

## 1. Ideation

- One-sentence test: When [CHARACTER] wants [GOAL], [OBSTACLE] forces them to [CHOICE], or else [STAKES].
- If it can't be filled in, it is a vibe, not a story. That is fine for a reel, but be clear which one it is.
- Start from a feeling, use personal detail, borrow structure rather than content, combine two unrelated things.
- Moodboard: collect 15-30 frames, cut to 6-9 that share light, palette and mood. Label why each is there. Pull a 5-colour palette and use it in wardrobe, set and grade.

## 2. Story

| Beat | Job |
|---|---|
| Hook (0-3 s) | Motion, a question or the most striking image. No logo, no hello |
| Setup | Who, what they want, what is in the way |
| Escalation | Each beat costs more. Cut scenes that repeat a job |
| Turn | Expectations flip |
| Payoff | Pay back what was planted. Change, or call to action |

- Want versus need: the gap is the story. Character shows in choices under pressure.
- Show, don't tell. Enter late, leave early. Be specific. Put some tension in every scene. One idea per film. Use subtext.
- Screenplay: INT./EXT. LOCATION - DAY/NIGHT, present tense, about 1 page per minute.
- Short-form: a two-column Visual | Audio script is often faster.

## 3. Visual language

- Sizes: ECU detail, CU emotion, MCU dialogue, MS gesture, WS action, EWS place and scale. Wide to orient, close to feel.
- Angles: eye level neutral, low power, high vulnerability, overhead fate or pattern, Dutch tilt unease (rarely).
- Movement: static tension, push-in realisation, pull-out isolation or reveal, pan/tilt follow or reveal, tracking travels with the character, handheld urgency. Every move needs a motive.
- Composition: eyes on the top third line, look-room, three layers of depth, leading lines, negative space, symmetry for control.
- Lenses: 16-28mm space and distortion, 35-50mm natural, 85mm+ compression and isolation.
- 180-degree line: keep cameras on one side so screen direction holds.

## 4. Planning

Shot list columns: # | Size | Angle / move | Lens | Action | Audio

- One board panel per shot; stick figures are fine. Cut the boards to temp audio as an animatic to find pacing problems.
- For AI films, boards become start frames.
- Coverage: wide master, mediums, close-ups, inserts.
- Group by setup, not story order. Must-haves first. Add 30% to time estimates.

## 5. Production

- Three-point light: key at 45 degrees and brightest, fill softer at 1/2 to 1/4, back light for separation.
- Motivate every light. Large close source is soft. Keep shadows. Use practicals. Mix colour temperatures only on purpose.
- Kelvin: candle 2000, tungsten 3200, daylight 5600, overcast 7000, blue sky 10000.
- Shutter about 2x frame rate (1/50 at 24/25 fps). Set frame rate > shutter > aperture > ISO. ND outdoors.
- Lock white balance, focus and exposure. Shoot log only if it will be graded.
- Phone: main lens, locked exposure, no digital zoom.
- Audio: mic as close as possible, headphones on, 30 s of room tone per location, fridges/fans/AC off.
- Continuity: props, hair, wardrobe, glass levels, eyelines, screen direction. Photo after each setup.

## 6. AI video generation

Prompt order: Subject > Action (one clear verb) > Camera (size, move, angle) > Lens > Light (source, direction) > Look (grade, grain) > Sound

Consistency workflow:

1. Character sheet (front, full body, profile) from one real photo
2. Location still for each set
3. Start frame per shot from an image model
4. Animate the start frame with a short, specific prompt

Rules:

- Each reference has one job: identity, wardrobe or location.
- Restyles: "change X, keep Y". Don't describe motion the source already has.
- One major change per pass. No transitions inside a generation; join scenes in the edit.
- Test at 480-720p with an exact duration. Render final quality only once it works.
- Keep a short fallback prompt in case a long one errors.

Models the guide listed in December 2026 (not independently checked; re-check before spending money):

| Model | Suggested for |
|---|---|
| Veo 3.1 | Talking people, synced dialogue, first/last-frame control |
| Kling 3.0 / 4.0 | Value, human motion; 4K on 3.0, 30 s clips on 4.0 |
| Seedance 2.5 | Many image references, camera work, 30 s takes |
| Runway Gen-4.5 + Aleph | Editing existing footage, video-to-video |
| Higgsfield Genjutsu | Restyling a real clip while keeping performance and camera |

## 7. Sound

- Five layers: dialogue, room/ambience, foley, SFX, music. Everything ducks under dialogue.
- Never leave digital silence. Use J-cuts and L-cuts. Use off-screen sound to build the world. Consider dropping everything just before the turn.
- Target about -14 LUFS integrated, true peak below -1 dBTP. Check on phone speakers and cheap earbuds.
- Treat AI-generated audio as a draft: replace or layer it.
- Check the licence on every free sound file.

## 8. Edit and colour

- Order: organise and sync > paper edit > assembly > rough > fine > lock > grade and mix.
- Tracks: V1 main, V2 B-roll, A1 dialogue, A2 room tone, A3 music.
- Cut on action and on eyes. Vary shot length. Cut any shot that has told its story.
- Watch the next day with fresh eyes, and once with the sound off.
- Correct first, then grade. Protect skin tones. LUTs after correction at lower intensity. Use scopes.
- Captions: big, high contrast, inside the platform's safe zone.

## 9. Jobs to do for me in post

- Paper edit: from a timecoded transcript, build a 60 s structure with a hook in 3 s, one idea and a strong last line. Give in/out timecodes.
- Edit review: from a shot list with durations, flag drop-off points and shots that repeat a job.
- Captions QA: typos, lines over 42 characters, timing gaps.
- FFmpeg: conversions, proxies, batch renames, loudness normalisation.
- Music: 3 moods with BPM ranges, and where music should drop out.
- Packaging: titles, descriptions, chapters, thumbnail text options.
- The guide says DaVinci Resolve Studio 21.1 connects to Claude Code through File > Setup AI Assistants. Not independently checked.

Leave to me: selects, rhythm, final grade, final mix.

## 10. Checklist

**Before**

- [ ] One-sentence story
- [ ] Moodboard of 6-9 frames and palette
- [ ] Idea pressure-tested, then rewritten by me
- [ ] Script or A/V script
- [ ] Shot list and boards or animatic
- [ ] Locations, props, wardrobe locked

**During**

- [ ] Manual white balance, focus, exposure
- [ ] Shutter about 2x frame rate
- [ ] Mic close, headphones on
- [ ] 30 s room tone per location
- [ ] Wide, medium, close, inserts
- [ ] Continuity photos

**After**

- [ ] Organise, sync, transcribe
- [ ] Paper edit, then lock picture
- [ ] Five sound layers, about -14 LUFS
- [ ] Correct, then grade
- [ ] Captions checked
- [ ] Watched on a phone before posting
