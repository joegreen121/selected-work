"""A visible side-by-side of human-modelled pointer motion against the naive kind.

`--selftest` proves the distributions numerically.  This draws them, because the
difference is obvious to the eye once you see both trails at once: one bows,
overshoots and varies its spacing, the other is a straight line of evenly
spaced dots.
"""

from __future__ import annotations

import time

from . import human
from .policy import log

PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><title>pointer</title>
<style>
  html,body{margin:0;height:100%;background:#11161c;color:#dfe6ee;
            font:14px/1.5 system-ui,sans-serif;overflow:hidden}
  canvas{position:absolute;inset:0}
  #hud{position:absolute;left:18px;top:16px;z-index:2;pointer-events:none}
  h1{font-size:15px;margin:0 0 10px;font-weight:600;letter-spacing:.02em}
  .k{display:flex;align-items:center;gap:8px;margin:3px 0}
  .s{width:26px;height:3px;border-radius:2px}
  .n{color:#8d9aa8}
  #stat{position:absolute;right:18px;top:16px;z-index:2;text-align:right;
        font-variant-numeric:tabular-nums;color:#8d9aa8}
</style></head><body>
<canvas id="c"></canvas>
<div id="hud">
  <h1>pointer events, as the page receives them</h1>
  <div class="k"><div class="s" style="background:#4ec9a7"></div>
    <div>human model &mdash; curved, bell-shaped speed, overshoot</div></div>
  <div class="k"><div class="s" style="background:#e0685f"></div>
    <div>naive &mdash; straight line, constant speed</div></div>
  <div class="k n">dot spacing is speed: far apart = moving fast</div>
</div>
<div id="stat"></div>
<script>
  const c = document.getElementById('c'), x = c.getContext('2d');
  const stat = document.getElementById('stat');
  function size(){ c.width = innerWidth; c.height = innerHeight; }
  size(); addEventListener('resize', size);
  let colour = '#4ec9a7', last = null, lastT = 0, n = 0, fastest = 0;
  window.__mark = col => { colour = col; last = null; };
  window.__wipe = () => { x.clearRect(0,0,c.width,c.height); n = 0; fastest = 0; };
  addEventListener('mousemove', e => {
    const t = performance.now(), px = e.clientX, py = e.clientY;
    if (last) {
      const d = Math.hypot(px-last[0], py-last[1]), dt = Math.max(t-lastT, 1);
      const v = d/dt*1000;
      fastest = Math.max(fastest, v);
      x.strokeStyle = colour; x.globalAlpha = .5; x.lineWidth = 1;
      x.beginPath(); x.moveTo(last[0], last[1]); x.lineTo(px, py); x.stroke();
      x.globalAlpha = 1; x.fillStyle = colour;
      // Radius tracks instantaneous speed, so acceleration is visible.
      x.beginPath(); x.arc(px, py, Math.min(1 + v/650, 4.5), 0, 6.3); x.fill();
      n++;
      stat.textContent = n + ' events  |  peak ' + Math.round(fastest) + ' px/s';
    }
    last = [px, py]; lastT = t;
  });
</script></body></html>"""


def run(policy):
    """Open a window and draw both kinds of motion over the same targets."""
    from .browser import Session

    policy.headless = False          # there is nothing to watch otherwise
    with Session(policy) as sess:
        page = sess.page
        page.set_content(PAGE)
        width, height = policy.viewport
        time.sleep(0.8)

        # The same five targets are visited by each method, so the only
        # difference on screen is how the pointer got there.
        targets = [(width * fx, height * fy) for fx, fy in
                   ((0.80, 0.70), (0.18, 0.30), (0.62, 0.22),
                    (0.30, 0.78), (0.86, 0.38))]

        log("step", "drawing the human model (green)")
        page.evaluate("window.__mark('#4ec9a7')")
        sess.pointer = (width * 0.5, height * 0.5)
        page.mouse.move(*sess.pointer)
        for tx, ty in targets:
            sess.move_to(tx, ty)
            # A hand does not stop dead on arrival.
            for px, py, dt in human.drift(sess.pointer, 14):
                time.sleep(dt)
                page.mouse.move(px, py)
            human.pause(0.3, 0.4)

        log("step", "drawing the naive version (red) over the same targets")
        page.evaluate("window.__mark('#e0685f')")
        page.mouse.move(width * 0.5, height * 0.5)
        for tx, ty in targets:
            # What automation normally does: linear interpolation, fixed steps,
            # no pause, no tremor, no correction.
            page.mouse.move(tx, ty, steps=25)
            time.sleep(0.25)

        log("ok", "both trails drawn; the window stays up for 25s")
        counted = page.evaluate("document.getElementById('stat').textContent")
        log("info", f"page recorded {counted}")
        time.sleep(25)
    return 0
