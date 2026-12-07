// Test Constitución: toda la CE (1-169) y flechas con color en el modo «SRS con botones».
const { chromium } = require(require('child_process').execSync('npm root -g').toString().trim() + '/playwright');
(async () => {
  const b = await chromium.launch(); const errs = []; const fallos = [];
  const ok = (c, m) => { console.log((c ? 'OK  ' : 'MAL ') + m); if (!c) fallos.push(m); };
  const p = await (await b.newContext({ viewport:{ width:1280, height:900 } })).newPage();
  p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://localhost:8765/oposicion.html#/ce/test'); await p.waitForTimeout(1500);
  const nuevas = await p.evaluate(() => +document.querySelector('.rg-kpis .rg-kpi .v').textContent);
  ok(nuevas === 169, 'nuevas = 169 (' + nuevas + ')');
  await p.click('#ce-elegir'); await p.waitForTimeout(300);
  ok(await p.locator('[data-u="X"]').count() === 1 && await p.locator('[data-u="VIII.3"]').count() === 1, 'unidades del Título X y del capítulo 3.º del Título VIII en la selección');
  await p.click('[data-que="todos"]'); await p.click('[data-u="X"]'); await p.waitForTimeout(200);
  await p.click('[data-empezar]'); await p.waitForTimeout(600);
  ok(/Art\. 16[6-9]/.test(await p.locator('#ce-card .ce-numq').first().innerText()), 'sale un artículo del Título X (166-169)');
  await p.keyboard.press('ArrowRight'); await p.waitForTimeout(300);   // primero revela
  ok(await p.locator('#ce-card.rev').count() === 1, '→ antes de revelar: revela');
  const color = async k => { await p.keyboard.press(k); await p.waitForTimeout(200);
    return p.evaluate(() => { const c = document.getElementById('ce-card'); return [c.dataset.dir, getComputedStyle(c.querySelector('.ce-frente')).backgroundColor]; }); };
  let r = await color('ArrowRight'); ok(r[0] === 'si' && r[1] === 'rgb(21, 128, 61)', '→ verde ' + r); await p.waitForTimeout(500);
  await p.keyboard.press(' '); await p.waitForTimeout(300);
  r = await color('ArrowLeft'); ok(r[0] === 'no' && r[1] === 'rgb(220, 38, 38)', '← rojo ' + r); await p.waitForTimeout(500);
  await p.keyboard.press(' '); await p.waitForTimeout(300);
  r = await color('ArrowUp'); ok(r[0] === 'dude' && r[1] === 'rgb(234, 88, 12)', '↑ naranja ' + r); await p.waitForTimeout(500);
  ok(/3 repasadas/.test(await p.locator('.srs-barra').innerText()), 'tres calificaciones hechas');
  console.log('errores de consola:', errs.length ? errs : 'ninguno'); await b.close();
  if (fallos.length || errs.length) process.exit(1);
})();
