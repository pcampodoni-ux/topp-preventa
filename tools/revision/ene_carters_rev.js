// Revisión del pedido de enero, Carter's/OshKosh: pegar en una pestaña de www.carters.com/robots.txt. Compara cada producto publicado con la web.
// window.__REV = {codigo: {gone:1} | {falta:[talles agotados], p: USD de hoy}} (solo lo que cambió). window.__revErr = no se pudieron leer.
(async () => {
  const B = 'https://topp.wowcyk.com/', o = { cache: 'no-store' };
  const idx = await (await fetch(B + 'index.html?t=' + Date.now(), o)).text(), tsv = (await (await fetch(B + 'tools/ene_carters.tsv?t=' + Date.now(), o)).text()).trim().split('\n').map(l => l.split('\t'));
  const h = tsv[0], U = {}; for (const r of tsv.slice(1)) U[r[h.indexOf('code')]] = +r[h.indexOf('usd')];
  const E = {}; for (const m of idx.matchAll(/data-marca="(carters|oshkosh)"[^>]*data-talles="([^"]*)" data-code="([^"]+)"/g)) E[m[3]] = m[2].split('|');
  const N = { OS: 'Único', NS: 'Único', 'ONE SIZE': 'Único', 'NO SIZE': 'Único', '6/6X': '6-6X', '6X': '6-6X', 'PREEMIE (UP TO 6LBS)': 'PRE', PREEMIE: 'PRE' }, A = { XS: '4-5', S: '6-7', M: '8', L: '10-12', XL: '14' };
  const norm = s => { const u = s.toUpperCase().trim().replace(/^(\d+)R$/, '$1'); return [N[u] || u, A[u] || u]; };
  window.__REV = {}; window.__revErr = []; window.__revDone = 0; const q = Object.keys(E); window.__revTotal = q.length;
  async function one(c) {
    const r = await fetch('/p/x/V_' + c); if (r.status === 404) return { gone: 1 }; if (!r.ok) throw 0;
    const t = await r.text(), d = new DOMParser().parseFromString(t, 'text/html'); let P = null;
    for (const s of d.querySelectorAll('script[type="application/ld+json"]')) { try { const j = JSON.parse(s.textContent); for (const x of (Array.isArray(j) ? j : [j])) if (x.hasVariant || (x['@type'] === 'Product' && !P)) P = x; } catch (e) {} }
    if (!P) { if (/c_websiteBrand/.test(t)) return { gone: 1 }; throw 0; }
    const vs = (P.hasVariant || [P]).map(z => ({ s: z.size || 'OS', p: +(z.offers && z.offers.price || 0), st: /InStock/.test(z.offers && z.offers.availability || '') })).filter(v => v.st);
    if (!vs.length) return { gone: 1 };
    const ok = new Set(vs.flatMap(v => norm(v.s))), falta = E[c].filter(x => !ok.has(x)), p = Math.max(...vs.map(v => v.p));
    return falta.length || Math.abs(p - U[c]) > .005 ? { falta, p } : null;
  }
  async function w() { while (q.length) { const c = q.shift(); let ok = false;
    for (let k = 0; k < 3 && !ok; k++) { try { const r = await one(c); if (r) window.__REV[c] = r; ok = true; } catch (e) { await new Promise(z => setTimeout(z, 3000)); } }
    if (!ok) window.__revErr.push(c); window.__revDone++; } }
  for (let i = 0; i < 6; i++) w();
  return window.__revTotal;
})()
