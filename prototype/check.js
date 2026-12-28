// Self-check for the speed prototype: bots ride the real course without a browser.
// Run: node prototype/check.js
const fs = require('fs'), path = require('path'), assert = require('assert');

const html = fs.readFileSync(path.join(__dirname, 'index.html'), 'utf8');
const script = html.slice(html.lastIndexOf('<script>') + 8, html.lastIndexOf('</script>'));
// Everything before the font and picture loading is plain game logic.
const logic = script.slice(0, script.indexOf('const face=new FontFace'));
assert(logic.length > 1000, 'index.html changed: loading marker not found');

// Stand-in for every DOM object the logic touches.
const dom = new Proxy(function () {}, { get: (t, k) => (k === Symbol.toPrimitive ? () => 0 : dom), apply: () => dom, set: () => true });
let seed = 1;
Math.random = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };

const bots = `
const gauss = () => Math.sqrt(-2 * Math.log(Math.random())) * Math.cos(TAU * Math.random());
// Reacts with a timing error of sd seconds, forgets a share of the animals, rolls downhill if skilled.
const player = (sd, miss, skilled) => () => { let target, error = 0, forgot = false; return () => {
  const next = obs.find(o => !o.st && o.x > h.x - 10);
  if (next !== target) { target = next; error = gauss() * sd; forgot = Math.random() < miss; }
  held.j = h.vy > 0 && h.lift ? 1 : 0;
  let roll = skilled && h.ground && slope(h.x) < -.15 ? 1 : 0;
  if (next && !forgot) {
    const eta = (next.x - h.x) / Math.max(h.gs, 1);
    if (next.k !== 'camel') { if (eta < .5 + error) roll = 1; }
    else if (h.ground && eta < .32 + error + 30 / h.gs) { roll = 0; jump(); held.j = 1; }
  }
  held.r = roll; }; };
const masher = () => () => { if (Math.random() < .05) jump(); held.j = Math.random() < .5 ? 1 : 0; if (Math.random() < .02) held.r ^= 1; };
const ride = bot => { begin(); const play = bot(); for (let i = 0; i < 120 * 200 && mode === 'run'; i++) { play(); step(1 / 120); parts = []; words = []; fx = []; halves = []; } return { finished: mode === 'done', time: clock, top: kmh(top), shoes: got, hits, kicks, cuts }; };
const jumpHeight = hold => { begin(); jump(); let best = 0; for (let i = 0; i < 120; i++) { held.j = hold; step(1 / 120); best = Math.max(best, h.y - at(h.x)); } return best; };
return { ride, jumpHeight, bots: { idle: () => () => {}, mash: masher, poor: player(.16, .35, false), ok: player(.09, .12, true), good: player(.03, 0, true) } };
}`;
const run = new Function('ASSETS', 'document', 'window', 'matchMedia', 'addEventListener', 'setTimeout', logic + bots);
const { ride, jumpHeight, bots: players } = run({}, dom, {}, () => ({ matches: false }), () => {}, () => {});

const median = {};
for (const [name, bot] of Object.entries(players)) {
  const runs = Array.from({ length: 25 }, () => ride(bot)).sort((a, b) => a.time - b.time);
  assert(runs.every(r => r.finished), name + ': every run must reach the finish');
  const m = runs[12];
  median[name] = m.time;
  console.log(name.padEnd(5), `median ${m.time.toFixed(1)}s (${runs[0].time.toFixed(1)}-${runs[24].time.toFixed(1)}), top ${m.top} km/h, shoes ${m.shoes}, hits ${m.hits}, kicks ${m.kicks}, cuts ${m.cuts}`);
}
assert(median.good < median.ok && median.ok < median.poor && median.poor < median.idle, 'better play must be faster');
assert(jumpHeight(1) > jumpHeight(0) * 1.3, 'holding the button must jump higher');
console.log('ok');
