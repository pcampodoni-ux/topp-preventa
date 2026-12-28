// Revisión del pedido de enero, GAP Factory: pegar en una pestaña de www.gapfactory.com. Solo listados (precio, promo del 50% y si sigue a la venta); los talles salen del workflow "Relevar GAP Factory".
// Devuelve {no:[ya no figuran], dif:{codigo:[USD publicado, USD hoy, inventario]}, bajo:[inventario Low: el workflow NO los trae, siguen a la venta]}
const B = 'https://topp.wowcyk.com/', tsv = (await (await fetch(B + 'tools/ene_gap.tsv?t=' + Date.now(), { cache: 'no-store' })).text()).trim().split('\n').map(l => l.split('\t')), h = tsv[0], U = {};
for (const r of tsv.slice(1)) U[r[h.indexOf('code')]] = +r[h.indexOf('usd')];
const A = {}; for (const [cid, dep] of [[1042786, 165], [1042787, 166], [1091767, 165], [1091779, 166], [1042785, 48], [1042766, 16]]) { let p = 0, tot = 1; while (p < tot) {
  const j = await (await fetch(`https://api.gapfactory.com/commerce/search/products/v2/cc?brand=gapfs&market=us&cid=${cid}&locale=en_US&pageSize=200&pageNumber=${p}&ignoreInventory=false&department=${dep}`)).json();
  tot = +j.pagination.pageNumberTotal; for (const s of j.products) for (const c of s.styleColors) A[c.ccId] = [+c.effectivePrice, (c.ccMarketingFlags || []).join('/'), c.inventoryStatus]; p++; } }
const out = { listados: Object.keys(A).length, no: [], dif: {}, bajo: [] };
for (const c in U) { const a = A[c]; if (!a) { out.no.push(c); continue; } const hoy = +(a[0] * (/Extra 50% off/i.test(a[1]) ? .5 : 1)).toFixed(2); if (/out/i.test(a[2])) { out.no.push(c); continue; } if (a[2] !== 'In Stock') out.bajo.push(c); if (Math.abs(hoy - U[c]) > .011) out.dif[c] = [U[c], hoy, a[2]]; }
JSON.stringify(out)
