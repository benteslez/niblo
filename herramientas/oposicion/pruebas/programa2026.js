// Programa de 2026 (BOE-A-2026-24839): bloque IV renumerado, IV.12 nuevo, IV.1 con la antigua IV.2 dentro,
// migración del progreso de B4T02 y examen a 100 minutos. Con `python3 -m http.server 8765` en la raíz.
const { chromium } = require(require('child_process').execSync('npm root -g').toString().trim() + '/playwright');
const U = 'http://localhost:8765/oposicion.html';
(async () => {
  const b = await chromium.launch(); const errs = []; let fallos = 0;
  const ok = (c, m) => { console.log((c ? 'OK  ' : 'MAL ') + m); if (!c) fallos++; };
  const ctx = await b.newContext({ viewport:{ width:1280, height:900 } }); const p = await ctx.newPage();
  p.on('pageerror', e => errs.push('pageerror: ' + e.message)); p.on('console', m => { if (m.type() === 'error') errs.push('consola: ' + m.text()); });
  const ahora = Date.now();
  await p.addInitScript(m => { if (!localStorage.getItem('gestion_hub_progreso_v2:local')) localStorage.setItem('gestion_hub_progreso_v2:local', JSON.stringify({
    'B4T02:sec:s5': { s:true, m }, 'B4T02:q:abc': { s:false, m, d:{ a:0, f:1 } }, 'B4T02:res:zz': { s:true, m, d:{ sec:'s7', x:'delegación' } } })); }, ahora);
  await p.goto(U); await p.waitForTimeout(2500);
  const g = await p.evaluate(() => ({
    ref: PROGRAMA_REF, n: TEMAS.length, porB: BLOQUES.map(b => b.total),
    iv: BLOQUES[3].temas.map(t => t.c + '=' + ID_POR_CODIGO[t.c]),
    ep12: EPIGRAFES['IV.12'], ep1: EPIGRAFES['IV.1'], ep31: EPIGRAFES['III.1'],
    plan: PLAN.find(x => x.b === 'B4').filas.map(f => f.temas.join('+')),
    planTodos: Object.keys(PLAN_DE_TEMA).length,
    min: [CONDICIONES.libre.min, CONDICIONES.promocion.min, CONDICIONES.extraordinaria.min],
    reales: TESTS_REALES.examenes.flatMap(x => x.preguntas.filter(q => q.tema === 'IV.12').map(q => x.id.split('-')[1] + q.n)),
    mig: ['B4T01:sec:Ls5', 'B4T01:q:abc', 'B4T01:res:zz'].map(k => JSON.stringify(prog.mapa[k] || null)),
    cargado: estado.temas.B4T01 && estado.temas.B4T01.sections.length, sinB4T02: !estado.temas.B4T02 && !TEMA_POR_ID.B4T02 }));
  ok(g.ref === 'BOE-A-2026-24839', 'referencia ' + g.ref);
  ok(g.n === 58 && g.porB.join() === '11,6,10,13,10,8', 'temas ' + g.n + ' · ' + g.porB.join());
  ok(g.iv.join() === 'IV.1=B4T01,IV.2=B4T03,IV.3=B4T04,IV.4=B4T05,IV.5=B4T06,IV.6=B4T07,IV.7=B4T08,IV.8=B4T09,IV.9=B4T10,IV.10=B4T11,IV.11=B4T12,IV.12=B4T14,IV.13=B4T13', g.iv.join());
  ok(/^La Administración electrónica\. .*Asistentes de inteligencia artificial/.test(g.ep12) && /decreto legislativo\.$/.test(g.ep1) && !/Administración electrónica/.test(g.ep31), 'epígrafes IV.12, IV.1 y III.1');
  ok(g.planTodos === 58 && g.plan.join() === 'B4T01+B4T03,B4T04,B4T05+B4T06,B4T07,B4T08,B4T09,B4T10,B4T11+B4T12+B4T13,B4T14', 'plan ' + g.plan.join());
  ok(g.min.join() === '100,100,100', 'minutos ' + g.min.join());
  ok(g.reales.sort().join() === 'P102,P103,X102', 'reales IV.12 ' + g.reales.join());
  ok(g.mig.every(x => x !== 'null') && JSON.parse(g.mig[2]).d.sec === 'Ls7', 'migración ' + g.mig.join(' '));
  ok(g.cargado === 39 && g.sinB4T02, 'IV.1 con 39 apartados (19 + 20) y sin B4T02 (' + g.cargado + ')');
  // pantallas
  for (const r of ['#/bloque/B4', '#/bloque/B3', '#/tema/B4T01/leer', '#/tema/B4T14', '#/tema/B4T03/leer', '#/plan', '#/plan/orden', '#/datos/plazos', '#/real']) {
    await p.goto(U + r); await p.waitForTimeout(700);
    const t = (await p.locator('body').innerText()).replace(/\s+/g, ' ');
    console.log('    ', r, '→', t.slice(0, 110));
  }
  await p.goto(U + '#/bloque/B4'); await p.waitForTimeout(600);
  const tarjetas = await p.locator('.tema2-epi').allInnerTexts();
  ok(tarjetas.length === 13 && /^IV\.12 · La Administración electrónica/.test(tarjetas[11]) && /^IV\.13 · La jurisdicción/.test(tarjetas[12]), 'tarjetas del bloque IV: ' + tarjetas.map(x => x.slice(0, 18)).join(' | '));
  await p.screenshot({ path: (process.env.SHOTS || '.') + '/p26-bloque4.png', fullPage:true });
  await p.goto(U + '#/tema/B4T01/leer'); await p.waitForTimeout(800);
  const h1 = await p.locator('h1').first().innerText();
  ok(/La ley\. Tipos de leyes/.test(h1), 'cabecera IV.1: ' + h1.slice(0, 120));
  await p.screenshot({ path: (process.env.SHOTS || '.') + '/p26-iv1.png' });
  ok(!errs.length, 'sin errores: ' + errs.join(' || '));
  await b.close(); process.exit(fallos ? 1 : 0);
})();
