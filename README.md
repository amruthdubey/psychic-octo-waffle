# Night Arcade

Two browser games, each a single HTML file. Open `index.html` for a menu, or go straight to a game below.

---

## Keyfall

A piano tile game in a single HTML file. Amber keys fall down four lanes; tap them from the bottom up and each one plays the next note of the song you picked. The tempo rises with every key. Miss a key or touch an empty lane and the song stops.

### Play

Open `keyfall/index.html` in any modern browser — no build step, no dependencies.

- **Touch / mouse:** tap the lanes
- **Keyboard:** `D` `F` `J` `K` (or `1`–`4`); `Space`/`Enter` to restart

Your best score for each song is saved in the browser.

**Songs** (all public domain): Ode to Joy (Beethoven), Für Elise (Beethoven), In the Hall of the Mountain King (Grieg), Canon in D (Pachelbel), Rondo alla Turca (Mozart), Minuet in G (Petzold), Jingle Bells (Pierpont), Twinkle, Twinkle, Little Star (traditional). Finish a song and it plays again faster, with an "Encore!" flash.

`keyfall.html` (in the repo root) is the same game without the document wrapper (the source used for the hosted version).

---

## Lantern Duel

A silhouette martial-arts fighting game on a lantern-lit rooftop at dusk. You play Kestrel (amber sash) against three AI rivals — Moth, Iron Crane and Grey Heron. Best of three rounds, 60 seconds each.

Open `lantern-duel/index.html` in a browser.

| Key | Action |
| --- | --- |
| `A` / `D` or arrows | Move |
| `W` / `S` | Jump / crouch |
| `J` | Punch (crouch + `J`: uppercut) |
| `K` | Kick (crouch + `K`: sweep; in the air: flying kick) |
| `J` then `K` | Crescent kick combo |
| `L` | Block (crouch-block stops sweeps; flying kicks beat a crouch block) |
| `Space` | Dash |

On phones, on-screen buttons appear automatically.

---

## Jarvis

A separate project: a voice assistant that runs on your computer. See [`jarvis/README.md`](jarvis/README.md).
