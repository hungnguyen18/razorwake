# Razorwake

A fast single-screen action roguelike built on the [Usagi Engine](https://usagiengine.com) (2D Lua, 320×180, 16-color PICO-8 palette).

**Dash through enemies to *mark* them, then cash out with a slash or a chaining return-dash. Marked kills refund your dash — keep the loop spinning.**

### ▶ [Play in your browser on itch.io](https://hungnguyen18.itch.io/razor)

## Play

- **Z** — slash (hits marked enemies for bonus damage)
- **X** — dash (i-frames; dash *through* enemies to mark them)
- **C** — return-dash (chains through every marked enemy at once)

Clear six rooms of chasers, chargers, and shooters, picking one upgrade between each.

## Run it

Requires the [Usagi Engine](https://usagiengine.com) CLI (`usagi`):

```sh
usagi run .       # play
usagi dev .       # play with live-reload
```

## Build / export

```sh
usagi export --target web      # web build (index.html + wasm + game.usagi)
usagi export                   # all platforms + portable .usagi bundle
```

Artifacts land in `export/` (git-ignored).

## Assets

Sprites are generated from a zero-dependency Python script (no Aseprite/Pillow needed):

```sh
python3 tools/generate_razorwake_atlas.py   # writes sprites.png
```

The sprite index contract lives in `data/razorwake_sprites.json`.

## Project layout

- `main.lua` — the whole game
- `sprites.png` — 16×16 sprite atlas (generated)
- `tools/generate_razorwake_atlas.py` — atlas generator
- `data/` — sprite index + tuning data
- `USAGI.md`, `meta/usagi.lua` — engine docs + LSP stubs
- `prototype/` — browser prototype of the next direction (open `prototype/index.html`; check with `node prototype/check.js`)
- `docs/LOG.md` — development log: decisions, open bugs, picture licences

## Audio

Sound effects are wired in code (`sfx.play(...)`) but ship silent until `.wav` files are added to a `sfx/` directory — file stems become sfx names (`slash.wav`, `kill.wav`, `return.wav`, …).
