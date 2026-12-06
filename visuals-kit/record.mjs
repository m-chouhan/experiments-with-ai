#!/usr/bin/env node
// Record a scripted run of a visual into GIF + MP4 + poster PNG.
//
//   node visuals-kit/record.mjs path/to/brain-view.record.mjs [--fps 30] [--gif-width 900] [--out dir]
//
// The page runs on a virtual clock (performance.now, Date.now, timers, requestAnimationFrame,
// CSS transitions, Math.random), so every frame is exact and every run is identical,
// however slow the screenshots are. A fake cursor shows clicks and drags.

import puppeteer from 'puppeteer-core';
import {execFileSync} from 'node:child_process';
import {mkdtempSync, mkdirSync, rmSync, statSync, copyFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {dirname, resolve, basename, join} from 'node:path';
import {pathToFileURL} from 'node:url';

const args = process.argv.slice(2);
const flag = (name, dflt) => { const i = args.indexOf(`--${name}`); return i >= 0 ? args[i + 1] : dflt; };
const scriptPath = resolve(args.find(a => a.endsWith('.mjs')) ?? '');
if (!scriptPath.endsWith('.mjs')) { console.error('usage: record.mjs <visual>.record.mjs [--fps 30] [--gif-width 900] [--out dir]'); process.exit(1); }

const script = await import(pathToFileURL(scriptPath));
const opt = {fps: 30, gifFps: 20, gifWidth: 900, width: 1100, height: 900, scale: 2, selector: 'body', ...script.options};
opt.fps = +flag('fps', opt.fps); opt.gifWidth = +flag('gif-width', opt.gifWidth);
const pageFile = resolve(dirname(scriptPath), opt.page);
const name = opt.name ?? basename(scriptPath, '.record.mjs');
const outDir = resolve(flag('out', join(dirname(pageFile), 'media')));
mkdirSync(outDir, {recursive: true});
const frameDir = mkdtempSync(join(tmpdir(), `rec-${name}-`));

// ---- runs in the page before any of its scripts ----
function virtualClock() {
  let now = 0, nextId = 1, seed = 20261205;
  const t0 = Date.now(), timers = new Map(), rafs = new Map(), tracked = new WeakMap();
  performance.now = () => now;
  Date.now = () => t0 + now;
  window.setTimeout = (fn, ms = 0, ...a) => { const id = nextId++; timers.set(id, {at: now + Math.max(0, +ms || 0), fn, a}); return id; };
  window.setInterval = (fn, ms = 0, ...a) => { const id = nextId++; const every = Math.max(1, +ms || 0); timers.set(id, {at: now + every, every, fn, a}); return id; };
  window.clearTimeout = window.clearInterval = id => timers.delete(id);
  window.requestAnimationFrame = fn => { const id = nextId++; rafs.set(id, fn); return id; };
  window.cancelAnimationFrame = id => rafs.delete(id);
  Math.random = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const run = f => { try { f(); } catch (e) { console.error(e); } };
  window.__vclock = {
    advance(ms) {
      const from = now, target = now + ms;
      for (;;) {                                   // timers due in this step, in time order
        let best = null;
        for (const e of timers) if (e[1].at <= target && (!best || e[1].at < best[1].at)) best = e;
        if (!best) break;
        const [id, t] = best;
        now = Math.max(now, t.at);
        if (t.every) t.at += t.every; else timers.delete(id);
        run(() => (typeof t.fn === 'function' ? t.fn(...t.a) : eval(t.fn)));
      }
      now = target;
      const cbs = [...rafs.values()]; rafs.clear();
      cbs.forEach(f => run(() => f(now)));
      for (const a of document.getAnimations()) { // CSS transitions/animations follow the same clock
        let s = tracked.get(a);
        if (!s) { s = {v0: from, c0: +(a.currentTime ?? 0)}; tracked.set(a, s); a.pause(); }
        const end = a.effect?.getComputedTiming().endTime ?? Infinity;
        const tNow = s.c0 + (now - s.v0);
        if (tNow >= end && end !== Infinity) a.finish(); else a.currentTime = tNow;
      }
    },
  };
}

function addCursor() {
  const c = document.createElement('div');
  c.id = '__cursor';
  Object.assign(c.style, {position: 'fixed', left: '0', top: '0', width: '22px', height: '22px', margin: '-11px 0 0 -11px',
    borderRadius: '50%', background: 'rgba(255,255,255,.85)', border: '2px solid rgba(0,0,0,.35)',
    boxShadow: '0 0 0 6px rgba(255,255,255,.12), 0 2px 8px rgba(0,0,0,.5)', pointerEvents: 'none', zIndex: 99999,
    opacity: '0', transform: 'scale(1)'});
  document.body.appendChild(c);
}

// ---- recorder ----
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: true, args: ['--hide-scrollbars', '--font-render-hinting=none'],
});
const page = await browser.newPage();
page.on('console', m => { if (['error', 'warn'].includes(m.type())) console.log(`[page ${m.type()}]`, m.text()); });
page.on('pageerror', e => console.log('[page error]', e.message));
await page.setViewport({width: opt.width, height: opt.height, deviceScaleFactor: opt.scale});
await page.emulateMediaFeatures([{name: 'prefers-reduced-motion', value: 'no-preference'}, {name: 'prefers-color-scheme', value: opt.theme ?? 'dark'}]);
await page.evaluateOnNewDocument(virtualClock);
await page.goto(pathToFileURL(pageFile).href + (opt.query ?? ''), {waitUntil: 'networkidle0'});
await page.evaluate(() => document.fonts.ready);
await page.evaluate(addCursor);

const stage = await page.$(opt.selector);
if (!stage) throw new Error(`selector not found: ${opt.selector}`);
await stage.scrollIntoView();
const pad = opt.pad ?? 0;
const clipOf = async () => { const b = await stage.boundingBox(); return {x: b.x - pad, y: b.y - pad, width: b.width + 2 * pad, height: b.height + 2 * pad}; };
let clip = await clipOf();

const dtMs = 1000 / opt.fps;
let frame = 0, cursor = {x: clip.x + clip.width / 2, y: clip.y + clip.height + 40};
const shoot = async () => {
  await page.evaluate(ms => window.__vclock.advance(ms), dtMs);
  await page.screenshot({path: join(frameDir, `f${String(frame++).padStart(5, '0')}.png`), clip, captureBeyondViewport: false});
};
const frames = sec => Math.max(1, Math.round(sec * opt.fps));
const ease = k => k < 0.5 ? 4 * k * k * k : 1 - (-2 * k + 2) ** 3 / 2;
const setCursor = (p, extra = {}) => page.evaluate((x, y, e) => {
  const c = document.getElementById('__cursor');
  c.style.left = x + 'px'; c.style.top = y + 'px'; Object.assign(c.style, e);
}, p.x, p.y, extra);
const centre = async (sel, index = 0) => {
  const els = await page.$$(sel);
  if (!els[index]) throw new Error(`no element ${sel} [${index}]`);
  const b = await els[index].boundingBox();
  return {x: b.x + b.width / 2, y: b.y + b.height / 2};
};
const glide = async (to, sec, {drag = false} = {}) => {
  const from = {...cursor}, n = frames(sec);
  for (let k = 1; k <= n; k++) {
    const e = ease(k / n);
    cursor = {x: from.x + (to.x - from.x) * e, y: from.y + (to.y - from.y) * e};
    await setCursor(cursor, {opacity: '1'});
    if (drag) await page.mouse.move(cursor.x, cursor.y);
    await shoot();
  }
  if (!drag) await page.mouse.move(cursor.x, cursor.y);
};

const blur = () => page.evaluate(() => document.activeElement?.blur?.());   // no focus rings in the video

const r = {
  page,
  /** keep recording for `sec` seconds */
  wait: async sec => { for (let k = frames(sec); k > 0; k--) await shoot(); },
  /** move the cursor onto element `index` of `sel` and click it */
  click: async (sel, index = 0, {move = 0.6, after = 0.15} = {}) => {
    await glide(await centre(sel, index), move);
    await setCursor(cursor, {transform: 'scale(.7)'});
    await page.mouse.click(cursor.x, cursor.y);
    await blur();
    await r.wait(0.08);
    await setCursor(cursor, {transform: 'scale(1)'});
    await r.wait(after);
  },
  /** press on element `index` of `sel`, drag by {dx, dy} screen pixels, release */
  drag: async (sel, index, {dx = 0, dy = 0}, {move = 0.6, dur = 0.9, after = 0.15} = {}) => {
    await glide(await centre(sel, index), move);
    await setCursor(cursor, {transform: 'scale(.7)'});
    await page.mouse.down();
    await r.wait(0.08);
    await glide({x: cursor.x + dx, y: cursor.y + dy}, dur, {drag: true});
    await page.mouse.up();
    await blur();
    await setCursor(cursor, {transform: 'scale(1)'});
    await r.wait(after);
  },
  /** glide the cursor away and fade it out */
  hideCursor: async (sec = 0.4) => {
    await glide({x: clip.x + clip.width + 30, y: clip.y + clip.height - 30}, sec);
    await setCursor(cursor, {opacity: '0'});
  },
  /** run code in the page (its top-level `let`/`const` names are visible by name) */
  eval: (fn, ...a) => page.evaluate(fn, ...a),
  /** keep the frame size fixed but re-measure where the stage is (after layout changes) */
  remeasure: async () => { clip = await clipOf(); },
};

const t0 = Date.now();
await script.default(r);
await browser.close();
console.log(`${frame} frames (${(frame / opt.fps).toFixed(1)}s of video) in ${((Date.now() - t0) / 1000).toFixed(0)}s`);

// ---- encode ----
const ff = (...a) => execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...a], {stdio: 'inherit'});
const input = ['-framerate', String(opt.fps), '-i', join(frameDir, 'f%05d.png')];
const gif = join(outDir, `${name}.gif`), mp4 = join(outDir, `${name}.mp4`), png = join(outDir, `${name}.png`);
ff(...input, '-vf', `fps=${opt.gifFps},scale=${opt.gifWidth}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=256:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle`, gif);
ff(...input, '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-movflags', '+faststart', mp4);
copyFileSync(join(frameDir, `f${String(Math.min(frame - 1, Math.round((opt.poster ?? 0.5) * (frame - 1)))).padStart(5, '0')}.png`), png);
rmSync(frameDir, {recursive: true, force: true});
const mb = f => (statSync(f).size / 1e6).toFixed(1) + ' MB';
console.log(`gif  ${gif}  ${mb(gif)}\nmp4  ${mp4}  ${mb(mp4)}\npng  ${png}  ${mb(png)}`);
