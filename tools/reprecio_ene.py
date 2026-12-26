#!/usr/bin/env python3
"""Recalcula los precios del pedido de enero con la fórmula vigente (precio.COT y precio.FLETE_KG) sobre tools/ene_*.tsv.
No toca el precio de los packs de bodies (Patricio, 26/12 17:22) ni los precios fijos. Lo que queda apenas debajo del mínimo sigue publicado.
Uso: reprecio_ene.py [--seco]"""
import csv, json, os, re, sys
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
import precio as P, regla_precios as R
def x900(v): return int(round((v + 100) / 1000)) * 1000 - 100
cambios = []; filas = []
for f in ('ene_carters', 'ene_gap', 'ene_hm'):
    p = os.path.join(T, f + '.tsv'); rows = list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t')); cols = list(rows[0])
    for r in rows:
        usd = float(r['usd']); act = int(r['fijo']); cat = r['cat']; n = r['nombre']
        nuevo, c, rol = R.regla(cat, n, usd)
        if cat == 'Pijamas' and re.match('(GAP · )?Pack 2', n): c = (usd * 1.07 + .43 * P.FLETE_KG + .85) * P.COT; nuevo = min(x900(c + 15 * P.COT), 59900)
        if cat == 'Packs de Bodies':
            k = R.n_pack(n, 2); c = (usd * 1.07 + .06 * k * P.FLETE_KG + .85) * P.COT; nuevo = act
        if cat == 'Pijamas de Polar' or r['code'] in R.FIJOS or r['code'] in R.FORZADOS or nuevo is None: nuevo = act
        # 26/12 17:35, Patricio: sets de 3 piezas que en castellano dicen "Set Body y Pantalón" (se cobraban como de 2) a $49.900;
        # el de corazones 1V259010 queda a $44.900. Costo con el peso de 3 piezas (200 g).
        if cat == 'Sets 2 Piezas' and '3 Piezas' not in n and re.search('3-piece', r['en'], re.I):
            c = (usd * 1.07 + .2 * P.FLETE_KG + .85) * P.COT; nuevo = 44900 if r['code'] == '1V259010' else 49900
        if nuevo != act: cambios.append((r['marca'], cat, r['code'], n, act, nuevo))
        r['fijo'] = str(nuevo); r['costo'] = str(round(c)); filas.append((r['marca'], cat, r['code'], n, r['en'], usd, act, nuevo, round(c)))
    if '--seco' not in sys.argv:
        w = csv.DictWriter(open(p, 'w', encoding='utf-8', newline=''), cols, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(rows)
json.dump({'cambios': cambios, 'filas': filas}, open('/tmp/reprecio.json', 'w'), ensure_ascii=False)
print(len(filas), 'productos;', len(cambios), 'cambian')
