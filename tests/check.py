"""Regressão da campanha. Não altera os dados do navegador do jogador."""
import itertools
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
pilot = (root / "tests" / "pilot.js").read_text(encoding="utf-8")
pw = sync_playwright().start()
b = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"), args=["--disable-gpu"])
errors = []


def page(w, h):
    tab = b.new_page(viewport={"width": w, "height": h})
    tab.on("pageerror", lambda error: errors.append(str(error)))
    tab.add_init_script("""
        window.requestAnimationFrame = () => 0;
        let seed0 = 345;
        Math.random=()=>((seed0=Math.imul(1664525, seed0)+1013904223>>>0)/4294967296);
    """)
    tab.goto((root / "index.html").as_uri() + ("?landscape=1" if w>h else "?landscape=0"))
    tab.evaluate("document.fonts.ready.then(()=>true)")
    tab.evaluate("autoFull=false; muted=true; draw()")
    return tab


a = page(844, 390)
E = a.evaluate


def test(label, js):
    assert E(js), label
    print("OK", label)


test("intro and first orbit", """() => {
  journey();
  for (let i = 0; i < 1080; i++) step(0, 0, false);
  draw();
  return scene === "base" && selected === 0;
}""")
test("paired kills", """() => {
  depart();
  beginFlight();
  let e = spawn(1, 90, 90, 1),
    e2 = spawn(1, 90, 90, 1);
  fire(e, 10, 10, 0, 2);
  shots = Array.from({ length: 3 }, () => ({ x: 90, y: 100, dx: 0, power: 9 }));
  resolveShots();
  damage(e, 50);
  return (
    e.dead &&
    enemy.length === 1 &&
    e2.hp === 9 &&
    kills === 1 &&
    score === 100 &&
    bursts.length === 1 &&
    p.xp === 1 &&
    !hostile.length
  );
}""")
test("shield", """() => {
  enemy = [];
  equipItem(6);
  let b = () => ({ x: p.x, y: p.y - 28, dx: 0, dy: 1, damage: 4 });
  hostile = [b()];
  step(0, 0, false);
  for (let i = 0; i < 47; i++) step(0, 0, false);
  hostile = [b()];
  step(0, 0, false);
  let ok = p.cells.join() === "252,300";
  wave = 24;
  for (let i = 0; i < 252; i++) step(0, 0, false);
  ok = ok && p.cells.join() === "0,48";
  for (let i = 0; i < 48; i++) step(0, 0, false);
  p.inv = 0;
  beamHit(p.x, p.y - 20, 9);
  return ok && p.cells.join() === "0,0" && p.hp === 91;
}""")
test("dash", """() => {
  p.inv = 0;
  p.request = true;
  p.ready = 0;
  let x = p.x;
  maneuver(1, 0);
  danger((u, v) => u === x, 22);
  let ok = p.ready === 60 && p.perfect === 42;
  for (let i = 0; i < 60; i++) maneuver(0, 0);
  return ok && p.ready === 0;
}""")
test("settle once", """() => {
  settle();
  settle();
  return (
    db.cash === 100 && db.chips === 1 && db.j.path.length === 1 && db.j.receipt.cash === 100
  );
}""")
a.reload()
E("draw()")
test("reload reward", """() => {
  continueTrip();
  if (scene !== "report") return false;
  acknowledge(true);
  browse = 1;
  focusId = "equip";
  buy(3);
  draw();
  dockKey("ArrowRight");
  dockKey("Enter");
  for (let i = 0; i < forgeDuration; i++) update();
  draw();
  dockKey("Enter");
  return db.cash === 10 && db.chips === 0 && db.built[1] && db.active === 1;
}""")
test("no funds", """() => {
  buy(0);
  return !promptBox && db.cash === 10;
}""")
test("ten switches", """() => {
  for (let i = 0; i < 10; i++) {
    browse = i % 2;
    buy(3);
  }
  showBase();
  depart();
  beginFlight();
  return p.hp === 125 && p.mods.includes(6) && p.life === 2;
}""")
test("loss", """() => {
  p.life = 1;
  p.inv = 0;
  hit(500);
  return scene === "failed" && db.cash === 10 && db.j.path.length === 1;
}""")
test("kit", """() => {
  db.cash = 500;
  buy(2);
  promptBox.action();
  showBase();
  depart();
  beginFlight();
  p.inv = 0;
  hit(100);
  return p.hp === 40 && !restore().j.kit;
}""")
a.reload()
E("draw()")
test("restart", """() => {
  continueTrip();
  return scene === "base" && db.j.path.length === 1 && db.cash === 470 && !db.j.kit;
}""")
test("new game", """() => {
  journey();
  return db.active === 1 && db.cash === 470 && db.j.path.length === 0 && !db.j.build;
}""")
test("backup", """() => {
  localStorage.setItem(slotName, "{");
  return restore().cash === 470;
}""")
test("no storage", """() => {
  Storage.prototype.setItem = () => {
    throw new Error();
  };
  save();
  draw();
  return volatileSave;
}""")
test("arcade isolated", """() => {
  arcade();
  return !campaign && p.hp === 100 && maxHP() === 100 && !p.mods.length;
}""")
a.close()

for w, h in [(360, 640), (960, 540)]:
    a = page(w, h)
    E = a.evaluate
    E(pilot)
    test(f"meteor split and cleanup {w}", """() => {
      journey();
      showBase();
      selected = 1;
      depart(true);
      beginFlight();
      const giant = rock(3, 180, 150, 0, 3.2, 77);
      shots = Array.from({length: 12}, () => ({x: 180, y: 160, dx: 0, power: 6, aimed: true}));
      resolveShots();
      damage(giant, 99);
      if (!giant.dead || enemy.length || kills !== 1 || score !== 95 ||
          shots.length !== 3 || ejecta.filter(b => b.broken).length !== 1) return false;
      rain();
      if (enemy.length !== 3 || enemy.some(e => e.type !== 0)) return false;
      for (const e of [...enemy]) damage(e, 6);
      if (pendingChips.length || enemy.length || kills !== 4 || marks) return false;
      for (let i = 0; i < 3; i++) {
        const crystal = rock(4, 50, 50, 0, 4, i);
        damage(crystal, 6);
        damage(crystal, 6);
        damage(crystal, 6);
      }
      if (!bonus || marks !== 3) return false;
      for (let i = 0; i < 1080; i++) {
        if (!travel) return false;
        autoPilot();
        if (i % 60 === 0) draw();
      }
      return !travel && !enemy.some(e => e.rock) && !pendingChips.length && !ejecta.length;
    }""")
    test(f"hangar fabrication {w}", """() => {
      journey();
      showBase();
      db.cash = 300;
      db.keys = 2;
      db.chips = 4;
      openBay();
      function tap(id) {
        draw();
        buttons.find(b => b.id === id).fn();
      }
      tap("s1");
      tap("equip");
      tap("yes");
      for (let i = 0; i < 60; i++) update();
      tap("equip");
      if (db.active || !db.built[1] || forgeShip !== 1 || !forgeFrames) return false;
      tap("s2");
      tap("equip");
      if (promptBox || db.built[2]) return false;
      for (let i = 0; i < 60; i++) update();
      tap("equip");
      tap("yes");
      tap("back");
      openBay();
      tap("s2");
      tap("equip");
      return !forgeFrames && db.active === 2 && db.cash === 80 && db.chips === 1;
    }""")
    test(f"audio routes and preview {w}", """() => {
      goHome();
      openMixer();
      draw();
      if (cueForScene() !== 'menu') return false;
      const tracks = new Set();
      for (let i = 0; i < 10; i++) {
        changePreview(1);
        tracks.add(cueForScene());
        if (!libraryAudio[cueForScene()]) return false;
      }
      closeMixer();
      if (tracks.size !== 10 || scene !== 'home') return false;
      journey();
      if (cueForScene() !== 'story') return false;
      showBase();
      if (cueForScene() !== 'base') return false;
      openBay();
      if (cueForScene() !== 'hangar') return false;
      showBase();
      selected = 1;
      depart(true);
      beginFlight();
      if (cueForScene() !== 'meteor') return false;
      pause();
      openMixer();
      draw();
      dockKey('ArrowDown');
      dockKey('ArrowRight');
      changePreview(1);
      if (cueForScene() !== 'alien') return false;
      goBack();
      goBack();
      if (mode !== 'play' || cueForScene() !== 'meteor') return false;
      tick = 1080;
      encounter();
      if (cueForScene() !== 'flight') return false;
      phase = 2;
      return cueForScene() === 'boss';
    }""")
    a.reload()
    test(f"saved mixer {w}", "levelsAudio[1] === 70 && muted")
    test(f"alien encounter {w}", """() => {
      journey();
      showBase();
      selected = 2;
      depart(true);
      beginFlight();
      const seen = new Set();
      for(let i=0; i<515; i++){
        step(0,0,false);
        if (enemy.some(e => e.brood == null)) return false;
        for (let e of enemy) seen.add(e.rank);
        if (i%45 === 0) draw();
      }
      const queen = enemy[0];
      if (enemy.length!==1 || !queen.leader || seen.size!==3) return false;
      for(let i=0;i<210;i++) step(0,0,false);
      if(!queen.beam || queen.hot) return false;
      draw();
      for(let i=0;i<25;i++) step(0,0,false);
      if(!queen.hot) return false;
      draw();
      const oldScore=score,oldKills=kills;
      shots=Array.from({length:3},()=>({x:queen.x,y:queen.y+10,dx:0,power:queen.max,aimed:true}));
      resolveShots();
      damage(queen,99);
      if(!bonus || !queen.dead || !hiveFall || hostile.length || enemy.length ||
          kills!==oldKills+1 || score!==oldScore+queen.val || shots.length!==2) return false;
      for(let i=0;i<90;i++) step(0,0,false);
      return !travel && !enemy.length && !hostile.length && !husks.length && phase===0;
    }""")
    test(f"photon laser {w}", """() => {
      journey();
      showBase();
      db.active = 0;
      selected = 0;
      depart(false);
      beginFlight();
      p.bombs = 2;
      const {x,y} = photonKey();
      if (!tapPhoton(x,y) || shots.length !== 1 || p.bombs !== 1) return false;
      for (let i=0; i<5;i++) spawn(1,p.x,p.y-45,1);
      const heavy=spawn(4,p.x,p.y-46,1);
      heavy.hp=heavy.max=1000;
      heavy.armor=0;
      resolveShots();
      if(kills!==5 || enemy.length!==1 || heavy.hp!==969 || launchLaser()) return false;
      const high=spawn(1,p.x+100,18,1);
      p.x+=100;
      resolveShots();
      if(!high.dead || shots[0].x!==p.x || heavy.hp!==969)return false;
      p.x-=100;
      for(let i=2;i<72;i++) resolveShots();
      if(heavy.hp!==626 || shots.length) return false;
      bombDrops=Array.from({length:3},()=>({x:p.x,y:p.y,life:100,spin:0}));
      movePhotons();
      if(p.bombs!==3 || bombDrops.length!==1) return false;
      db.active=1;
      if(launchLaser() || tapPhoton(x,y))return false;
      db.active=0;
      action('KeyE');
      settle();
      acknowledge(false);
      selected=3;
      depart(false);
      beginFlight();
      return p.bombs===2 && !bombDrops.length && !photonFX.length;
    }""")
    test(f"laser boss and recharge {w}", """() => {
      arcade();
      createBoss();
      boss.ready=true;
      boss.x=p.x;
      boss.y=100;
      const hp=boss.hp, behind=spawn(1,p.x,p.y+60,1);
      p.bombs=2;
      action('KeyQ');
      for(let i=0;i<72;i++) resolveShots();
      return hp-boss.hp===520 && !behind.dead && !shots.length && launchLaser() && p.bombs===0;
    }""")
    test(f"gamepad Y and fire {w}", """() => {
      arcade();
      p.bombs=3;
      const buttons=Array.from({length:16},()=>({pressed:false}));
      Object.defineProperty(navigator,'getGamepads',{configurable:true,value:()=>[{buttons,axes:[.7,0]}]});
      buttons[0].pressed=buttons[3].pressed=true;
      pad();pad();draw();
      const good = p.bombs===2 && !p.request && trigger && ax>.5;
      buttons[3].pressed=false;
      pad();
      buttons[3].pressed=true;
      pad();
      delete navigator.getGamepads;
      return good && p.bombs===2 && shots.length===1;
    }""")
    a.close()

routes = """(path) => {
  seed0 = 345;
  db = fresh();
  journey();
  showBase();
  let retries = 0,
    flags = [],
    results = [];
  for (let n = 0; n < 3; n++) {
    selected = n * 3 + path[n];
    let a = 0;
    do {
      depart(a < 2 && path[n] > 0);
      beginFlight();
      let seen = 0;
      for (let f = 0; f < 15000 && mode !== "dock"; f++) {
        autoPilot();
        if (phase === 2 && enemy.length) flags.push("dirty");
        if (phase === 3) seen = 1;
        if (phase === 4 && (enemy.length || hostile.length)) flags.push("dead");
      }
      if (!seen) flags.push("no boss");
      if (scene === "report") break;
      retries++;
      a++;
    } while (scene === "failed" && a < 5);
    if (scene !== "report") return ["failed", n, scene, flags];
    results.push([targetId, p.life, p.hp]);
    let money = db.cash;
    settle();
    if (db.cash != money) flags.push("duplicate");
    acknowledge(false);
  }
  depart();
  goBack();
  return [scene, db.j.done, retries, flags, results];
}"""

if "--routes" in sys.argv:
    for w, h in [(360, 640), (960, 540)]:
        tab = page(w, h)
        tab.evaluate(pilot)
        for path in itertools.product(range(3), repeat=3):
            result = tab.evaluate(routes, path)
            print(w, path, result, flush=True)
            assert result[0] == "summary" and result[1] and not result[3], result
            assert [row[0] for row in result[4]] == [3*n+r for n,r in enumerate(path)]
        tab.close()

b.close()
pw.stop()
assert not errors, errors
