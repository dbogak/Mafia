const LIGHTS_OUT_FROM = 500;
const LIGHTS_OUT_UNTIL = 2900;
const STAY_LIT = 0.04;

/** From the farthest row of houses to the nearest; sizes are shares of the screen height. */
const ROWS = [
  { color: "#2b0d1f", low: 0.30, high: 0.52, width: 0.085, light: 0.45 },
  { color: "#1d0916", low: 0.20, high: 0.38, width: 0.115, light: 0.75 },
  { color: "#10050c", low: 0.10, high: 0.24, width: 0.150, light: 1.00 },
];

/** Draws a night skyline whose windows go dark one by one, with rain over it. With `still` it is one dark, motionless picture. */
export function drawCity(canvas, { still = false } = {}) {
  const pen = canvas.getContext("2d");
  const started = performance.now();
  let width, height, houses, windows, rain;

  function build() {
    const scale = Math.min(devicePixelRatio, 2);
    width = canvas.clientWidth;
    height = canvas.clientHeight;
    canvas.width = width * scale;
    canvas.height = height * scale;

    const random = seededRandom(1929); // the same city after every resize
    houses = [];
    windows = [];
    ROWS.forEach((row, depth) => addRow(row, depth, random));
    windows = windows.filter(w => !houses.some(h => h.depth > w.depth && covers(h, w)));
    rain = Array.from({ length: still ? 0 : Math.round(width / 9) }, () => ({
      x: Math.random() * width * 1.2, y: Math.random() * height, speed: 0.9 + Math.random() * 0.7,
    }));
  }

  function addRow(row, depth, random) {
    for (let x = -random() * row.width * height; x < width;) {
      const w = row.width * height * (0.7 + random() * 0.7);
      const h = height * (row.low + random() * (row.high - row.low));
      addHouse(x, w, h, row, depth, random);
      if (random() < 0.55) { // stepped tower of the 1930s, sometimes with a spire
        const step = w * 0.55;
        addHouse(x + (w - step) / 2, step, h * 1.16, row, depth, random, h);
        if (random() < 0.5) houses.push({ x: x + w / 2 - 1, y: height - h * 1.32, w: 2, h: h * 0.2, depth, color: row.color });
      }
      x += w - 1; // a small overlap, so the sky does not shine through the joints
    }
  }

  /** `base` is the height of the house below, so that a tower gets windows only above it. */
  function addHouse(x, w, h, row, depth, random, base = 0) {
    houses.push({ x, y: height - h, w, h, depth, color: row.color });
    const size = height * 0.009 * (1 + depth * 0.35);
    const gap = size * 2.3;
    for (let wx = x + gap * 0.7; wx + size < x + w - gap * 0.4; wx += gap) {
      for (let wy = height - h + gap; wy + size * 1.5 < height - base; wy += gap * 1.25) {
        if (random() > 0.42) continue;
        const outAt = random() < STAY_LIT ? Infinity : LIGHTS_OUT_FROM + random() * (LIGHTS_OUT_UNTIL - LIGHTS_OUT_FROM);
        windows.push({ x: wx, y: wy, w: size, h: size * 1.5, depth, outAt, light: row.light * (0.6 + random() * 0.4) });
      }
    }
  }

  function draw(now) {
    const time = still ? Infinity : now - started;
    const scale = canvas.width / width;
    pen.setTransform(scale, 0, 0, scale, 0, 0);
    pen.clearRect(0, 0, width, height);

    for (const house of houses) {
      pen.fillStyle = house.color;
      pen.fillRect(house.x, house.y, house.w, house.h);
    }

    windows = windows.filter(w => w.outAt > time || w.outAt === Infinity);
    pen.fillStyle = "#f6cd74";
    for (const w of windows) {
      pen.globalAlpha = w.light;
      pen.fillRect(w.x, w.y, w.w, w.h);
    }

    pen.globalAlpha = 0.2;
    pen.strokeStyle = "#dcc9d6";
    pen.beginPath();
    for (const drop of rain) {
      const y = (drop.y + time * drop.speed) % (height + 40) - 20;
      const x = drop.x - y * 0.18;
      pen.moveTo(x, y);
      pen.lineTo(x - 3.5, y + 19);
    }
    pen.stroke();
    pen.globalAlpha = 1;
    if (!still) requestAnimationFrame(draw);
  }

  build();
  addEventListener("resize", () => { build(); if (still) draw(); });
  draw(started);
}

const covers = (house, w) => w.x + w.w > house.x && w.x < house.x + house.w && w.y + w.h > house.y;

/** Small repeatable random generator (mulberry32). */
function seededRandom(seed) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
