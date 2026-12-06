# visuals-kit

Shared tooling for the blog's interactive maths visuals (plain HTML + D3 + KaTeX, no build step).

## Record a visual for Medium

Medium can't run JavaScript or LaTeX, so each interactive page gets a short scripted demo, recorded to GIF.

```sh
cd visuals-kit && npm install          # once: puppeteer-core, drives your installed Chrome
node visuals-kit/record.mjs experiments/004-teaching-a-neural-net-tic-tac-toe/visuals/brain-view.record.mjs
```

This writes `media/<name>.gif` (for Medium), `.mp4` (site / social) and `.png` (poster) next to the page.

The page runs on a **virtual clock**: `performance.now`, `Date.now`, timers, `requestAnimationFrame`,
CSS transitions and `Math.random` (seeded) are all faked. Every frame is exact and every run is
identical, however slow the screenshots are. Pages need no changes to be recordable.

### A record script

Put it next to the page as `<name>.record.mjs`:

```js
export const options = {page: './brain-view.html', selector: '.stage', poster: 0.45};

export default async function (r) {
  await r.eval(() => { board = Array(9).fill(''); update(); });  // page's top-level names are visible
  await r.wait(1.2);                       // keep recording for 1.2 s
  await r.click('.input', 0);              // fake cursor glides to the 1st .input and clicks
  await r.drag('.syn', 1, {dy: 60});       // press, drag 60 px down, release
  await r.hideCursor();
  await r.wait(1.5);
}
```

| option | default | |
|---|---|---|
| `page` | required | HTML file, relative to the script |
| `selector` | `body` | element to crop the video to |
| `width`, `height` | 1100, 900 | browser viewport (make it tall enough to hold `selector`) |
| `scale` | 2 | device pixel ratio of captured frames |
| `fps`, `gifFps`, `gifWidth` | 30, 20, 900 | video rate, GIF rate and width (`--fps`, `--gif-width` on the CLI) |
| `pad` | 0 | extra pixels around the crop |
| `poster` | 0.5 | where in the run (0–1) the poster PNG is taken |
| `theme` | `dark` | `prefers-color-scheme` to emulate |

Medium's upload limit is 25 MB. Keep GIFs under ~20 s, or lower `gifWidth`/`gifFps`.

## House style

See the style notes in each experiment's visuals. In short: a *brain view* (organic, signals, draggable) and a
*maths view* (bracketed arrays + KaTeX), never mixed. Palette: plus `#5ee0b0`, minus `#ff7a59`, glow `#ffd36e`.
Fonts: Caveat, Inter, JetBrains Mono. Wire thickness = |w|, colour = sign.

## Next

`theme.css`, `neuro.js` (blob, dendrite, sparks, mover/tidy) and `mathcard.js` (matrix grids, stepThrough)
get pulled out of the 004 visuals when the multi-neuron view needs them, not before.
