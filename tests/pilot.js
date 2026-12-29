window.autoPilot = () => {
  let u = 0,
    v = 0;
  if (mode === 'upgrade') {
    if (!delay) {
      let a = [6, 10, 11, 2, 1, 0, 7, 3, 8, 9, 5, 4].find((n) => choice.includes(n));
      if (a == null) finishPick();
      else choose(choice.indexOf(a));
    }
  }
  if (mode === 'swap' && !delay) swap(slots(pending).length - 1);
  if (mode === 'between' && !delay) nextRun();
  if (mode === 'play') {
    let target = enemy
      .filter((e) => e.y < p.y - 20 && !(e === boss && locked()))
      .sort((a, b) => abs(a.x - p.x) - abs(b.x - p.x) - (a.y - b.y) * 0.32)[0];
    let dest = target ? target.x : 180 + 100 * sin(tick / 90),
      best = Infinity;
    for (let i = -1; i <= 1; i++)
      for (let j = -1; j <= 1; j++) {
        let s = 0;
        for (let h of [4, 10, 17]) {
          let x = clamp(
              p.x + (i * h * p.spd * (landscape ? 1.64 : 1)) / max(1, hypot(i, j)),
              L + 16,
              R - 16,
            ),
            y = clamp(p.y + (j * h * p.spd) / max(1, hypot(i, j)), 74, 570);
          s += abs(x - dest) + abs(y - 500 - 38 * sin(tick / 87)) * 0.55;
          if (!p.inv) {
            for (let b of hostile)
              s += max(0, 30 - hypot(b.x + b.dx * h - x, b.y + b.dy * h - y)) * 11;
            for (let e of enemy) s += max(0, 50 - hypot(e.x - x, e.y + e.v * h - y)) * 14;
          }
        }
        if (s < best) {
          best = s;
          u = i;
          v = j;
        }
      }
    if (
      !p.ready &&
      !p.inv &&
      (hostile.some((b) => hypot(b.x + b.dx * 4 - p.x, b.y + b.dy * 4 - p.y) < 10) ||
        enemy.some(
          (e) =>
            (e.beam &&
              e.charge >= (e.t === 5 ? 60 : 53) &&
              abs((e.t === 8 ? e.x : e.lock) - p.x) < 14) ||
            (e.t === 7 && hypot(p.x - e.x, p.y - e.y) < 42),
        ))
    ) {
      action('ShiftLeft');
      u = p.x > 180 ? -1 : 1;
      v = 0;
    }
  }
  step(u, v, true);
};
void 0;
