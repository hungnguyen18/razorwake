# Razorwake log

Newest entry first. Status tags, so that people and AI agents know what to trust:

| Tag | Meaning |
|---|---|
| **[VERIFIED]** | Read in this repo, or measured by running the code, on the date of the entry. |
| **[UNVERIFIED]** | From a secondary source, or not checked. Check it before relying on it. |
| **[PROPOSAL]** | A plan or an opinion. Still to be decided. |

## 2026-12-28: New direction, and a playable speed prototype

### Direction set by the owner

- The game needs its own art identity: striking, odd and good-looking. Nothing that reads as AI slop.
- It should feel like popular internet culture (memes, anime).
- The hero is the owner's picture of a chestnut horse with only two legs.
- Speed is the gameplay, as in Sonic: easy to play, start slow, end very fast, get past obstacles.

### Tried and rejected

| Version | Idea | Why it was dropped |
|---|---|---|
| 1 | Vietnamese water-puppet rhythm game | Looked like AI slop. |
| 2 | Collage of real photos: cut parts off animals, paste them on yourself, undo | Less slop, but nothing special in the art or the play, and boring. |
| 3 | Two-button gallop rhythm, one button per pair of hooves, in the current manga look | Replaced by version 4: the hero had to be the owner's horse, and the game had to be easier and about speed. |
| 4 | Speed runner, below | Waiting for the owner's verdict. |

Rules that came out of this **[PROPOSAL]**: use real photos; make exactly one thing wrong in the picture and play it straight; no procedurally drawn mascots, glows, gradients or decorative particles; no emoji and no jokes that announce themselves.

### The prototype

`prototype/index.html` is a browser prototype. It does not use Usagi, and `main.lua` is unchanged. Open the file directly, or serve the folder.

- **Controls:** the horse runs by itself. Z, Down or the left half of the screen rolls. X, Up, Space or the right half jumps; hold for a higher jump.
- **Rolling** gains speed downhill and cuts through rams and ponies. Ponies are also trampolines. Camels never give way: jump them or bounce off their backs.
- **No game over.** A hit costs speed and horseshoes. If the herd catches the horse, it kicks it forward and adds 3 seconds.
- **Course:** one fixed track in three stretches with rising top speeds, hills, ramps and loops.
- **Speed drives everything:** page colour, camera zoom, music tempo, key and number of instruments.
- **Look:** the world is drawn in grey, then thresholded through a 5x5 rotated halftone into two inks per page. The hero is pasted on top in full colour with a sticker edge.
- **Music:** Rossini's William Tell gallop, synthesized with Web Audio.

`horse.js`, the hero's picture, is not in the repo (see Pictures). Without it a CC0 black horse with four legs runs instead. The version with the real hero is in the owner's private Claude artifact "Razorwake ngựa tốc độ".

### Checks

`node prototype/check.js` rides the course with bots, 25 runs each **[VERIFIED]**:

| Bot | Median time | Hits in the median run |
|---|---|---|
| Good timing, forgets nothing | 61.9 s | 1 |
| Decent player | 65.1 s | 4 |
| Poor player who never rolls downhill | 77.1 s | 8 |
| Random button mashing | 79.9 s | 12 |
| No input at all | 90.8 s | 15 |

- Keys, touch, on-screen buttons, focus loss, finish and restart pass in headless Edge, with and without `horse.js` **[VERIFIED]**.
- Drawing a frame takes about 4 to 7 ms there, without a GPU **[VERIFIED]**.
- Not tested: a real phone, the sound by ear, and whether it is fun. Bots cannot tell.

Known weakness: mashing is almost as fast as a poor player, and doing nothing still finishes. That is deliberate for now (easy to play), but the reward for skill may be too small.

### Pictures and licences

| Asset | Source | Licence |
|---|---|---|
| Two-legged horse | Supplied by the owner, watermarked Wonderhumor.com | **Not cleared.** Kept out of git by `.gitignore`. |
| Ram | Flickr 52522609477, Great Sand Dunes National Park | Public Domain Mark **[VERIFIED]** |
| Field and hills | Flickr 51476580517, USDA | Public Domain Mark **[VERIFIED]** |
| Black horse | rawpixel 5918585 | CC0 according to Openverse **[UNVERIFIED]** on rawpixel |
| Camel | rawpixel 6068337 | CC0 according to Openverse **[UNVERIFIED]** on rawpixel |
| Pony | rawpixel 3286717 | CC0 according to Openverse **[UNVERIFIED]** on rawpixel |
| Dela Gothic One, subset | Google Fonts | SIL OFL 1.1, `prototype/OFL.txt` |

Before any public release with the two-legged horse, get permission, or rebuild the same pose from CC0 photos.

### Bugs found in the current game (`main.lua`), not fixed yet

All **[VERIFIED]** by reading the code at commit `d3ef1da`:

1. **Accidental picks.** The reward screen reads Z, X and C from its first frame (`update_reward`, line 372), and the end screen restarts on Z (line 169). Both are attack buttons, so a player who is still attacking picks a card or restarts without meaning to. Ignore input for about 0.4 s.
2. **Unfair spawn.** The room "Crossfire" puts a charger at (160, 90) (line 70), and the player spawns at (160, 92) (`spawn_room`, line 325).
3. **Lost run on live reload.** `local State = nil` (line 152) runs again on every save. `USAGI.md` says a capitalized global survives.

Also: five files in `data/` (`cards`, `encounters`, `enemies`, `methods`, `sprites`) and `tools/generate_lathe_atlas.py` look like leftovers from the earlier LATHE project. `main.lua` reads none of them. Decide whether to delete them.

### Next

1. The owner plays the prototype and says which parts feel dull or stiff. Tune the course and the constants at `/* ---- the ride ---- */`.
2. Decide what happens to the two-legged horse picture.
3. If the direction holds, port it to Usagi **[PROPOSAL]**. `gfx.sspr_ex` covers scaled and rotated sprites, `_config` allows about 320x180 to 640x360, and the halftone can become a post-process shader (`.fs` for desktop, `_es.fs` for web). The port replaces the current game, so decide first whether it stays under the same itch.io page.
4. Fix the three bugs above if the current game stays online.
