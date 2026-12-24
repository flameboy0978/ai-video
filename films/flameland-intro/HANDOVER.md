# Handover: rebuild the avatar in Blender

**Status:** picture, sound, voice and subtitles are finished as code; the final 1080p render is paused. The user rejected the avatar's look: it has to be rebuilt in Blender (through MCP for Blender on their PC) before anything is rendered.

## What the user wants
- An original, good-looking 3D avatar, realistic like in current games, not blocky or plastic.
- Outfit from their avatar board (ask them to attach it, it is not in this public repo and must not be committed): long black wool overcoat, white shirt, slim black tie, black suit, boots, wavy dark hair, light beard. Mysterious, confident, composed.
- He is an original character with that outfit, hair and attitude, not a copy of a real face. They have been told this.

## Do first
1. Build the avatar in Blender: skin with subsurface scattering, strand hair and beard, wool and cotton materials, properly fitted coat, natural hands and face.
2. Show the user a close-up and a full-body render. Do not go further until they like it.
3. Then bring him into the seven worlds, opening, hall and finale. Either export a rigged GLB for the existing three.js scenes, or rebuild and render the scenes in Blender. Test one scene and show it first.

## Where things are
- `film.js` timeline and titles; `w_*.js` one file per world; `human.js` and `tools/avatar.py` the current avatar (to be replaced); `timeline.js` voice line times.
- `python3 tools/fetch.py` downloads the free scans and textures; `audio/mix.py` builds the sound; `build.sh` renders and joins the film.
- 47 s, 1920x1080, 30 fps. Opening 0-8 s, seven games of 4 s each from 8 s, hall 36-40 s, finale 40-47 s. Keep these times so the sound stays in sync.
- `TREATMENT.md` has style, shot cards and pixel effects; `CREDITS.md` the sources; the repo's `CLAUDE.md` has the standing rules.
