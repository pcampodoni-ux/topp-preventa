#!/usr/bin/env python3
"""Pedido del 11/12/2026 (cierra dom 13/12 22 hs): Carter's, OshKosh y Skip Hop relevados de nuevo desde el navegador de Patricio.

Decisiones de Patricio (11/12):
  - Dólar $1.651.
  - Promo en el carrito: llevando 3 productos o más, 20% off SOLO en lo que no es liquidación (lo que Carter's le descuenta con el
    código FESTIVE: 20% desde USD 50 / 30% desde USD 75; excluye liquidación, doorbusters y Skip Hop). Esos productos van con promo=1.
  - Skip Hop: todo lo de oferta + las botellas y vasos (hora de comer y "on the go"), hasta USD 20.

Entrada: /tmp/raw11.json (lo que devuelve el extractor del navegador: code, name, brand, cl, seg, img, vs)
Salida: tools/pedido11.tsv (code cat gen nombre usd talles img fijo marca promo) para tools/armar_pedido.py

Precios:
  - Ropa: tools/regla_precios.py (costo real + ganancia por rol, techo por categoría) con COT 1.651. Packs de bodies a precio fijo
    ($54.900 pack de 3, $59.900 packs de 4 y 5) y polares a $35.900, siempre que dejen al menos USD 4; si no, precio de la regla.
  - No liquidación: el precio se calcula con el costo completo (12/12: antes descontaba FESTIVE, mal); con el 20% off tiene que seguir
    dejando al menos USD 4 tomando el costo con el 30% de FESTIVE (los pedidos de Patricio pasan de USD 75). Si no llega, sin promo.
  - Skip Hop: costo real con peso estimado por tipo + USD 8, redondeado a X.900; sin promo (Carter's no le aplica FESTIVE).
    Entran lo de oferta (hasta USD 20) y las botellas térmicas (hasta USD 25); no los repuestos de sorbetes ni los bolsos de botella.
"""
import csv, json, os, re, subprocess, sys, collections
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
import precio as P
import regla_precios as R

COT = 1651
P.COT = COT
MAX_CL = 20          # liquidación y Skip Hop: hasta USD 20 (talle más caro en stock)
MAX_PROMO = 25       # no liquidación (con FESTIVE): hasta USD 25 de lista
MIN_USD = 4
FESTIVE = 0.70       # costo real con FESTIVE 30% (pedido de más de USD 75)

# Como en los pedidos de noviembre: nada de Halloween, Acción de Gracias, Janucá ni disfraces (llegan en enero)
# 12/12: los 1.403 productos publicados el 11/12 (para "deja todos los productos": no sacar ninguno al corregir precios)
PUBLICADOS_11DIC = set(open(os.path.join(T, 'pedido11_publicados_11dic.txt')).read().split())

FUERA = re.compile(r'Halloween|Thanksgiving|Hanukkah|Pumpkin|Turkey|Costume', re.I)

raw = json.load(open(sys.argv[1] if len(sys.argv) > 1 else '/tmp/raw11.json'))
flags = {}
conv = []
for r in raw:
    if r.get('gone') or not r.get('vs'): continue
    seg = r.get('seg') or ''
    segs = set(seg.split(',')) if seg else set()
    kid = bool(segs) and all(s.startswith('4to14') for s in segs)
    adult = any('adult' in s or s in ('women', 'men') for s in segs)
    if FUERA.search(r['name']): continue
    conv.append({'code': r['code'], 'name': r['name'].replace('Pyjama', 'Pajama'), 'brand': r.get('brand') or 'carters', 'seg': 'Adult' if adult else ('Kid' if kid else ''),
                 'img': r.get('img', ''), 'vs': r['vs']})
    flags[r['code']] = r
json.dump(conv, open('/tmp/raw11_conv.json', 'w'))
out = subprocess.run([sys.executable, os.path.join(T, 'carters_traducir.py'), '--entrada', '/tmp/raw11_conv.json', '--salida', '/tmp/trad11.tsv',
                      '--max', str(MAX_PROMO)], capture_output=True, text=True, cwd=T)
print(out.stdout.strip()); print(out.stderr.strip()[-500:])

PESO_SH = [(r'Bottle|Tumbler', 220), (r'Cup|Sippy', 150), (r'Bowl|Plate|Utensil|Spoon|Fork|Snack|Container', 150), (r'Bib', 60),
           (r'Lunch|Backpack', 400), (r'Bag|Tote|Duffle', 450), (r'Tub', 900), (r'Towel|Hooded', 300), (r'Spout', 100), (r'Toy|Book|Plush|Rattle', 200)]

def costo(usd, peso_g):
    return (usd * 1.07 + peso_g / 1000 * 26.5 + 0.85) * COT

def x900(v):
    return int(round((v + 100) / 1000)) * 1000 - 100

rows = list(csv.DictReader(open('/tmp/trad11.tsv', encoding='utf-8'), delimiter='\t'))
quedan, inf = [], collections.Counter()
for r in rows:
    f = flags[r['code']]; usd = float(r['usd']); marca = r['marca']; cat = r['cat']
    cl = bool(f.get('cl'))
    promo = (marca != 'skiphop') and not cl
    botella = marca == 'skiphop' and re.search(r'Bottle', f['name']) and not re.search(r'Extra Straws|Bottle Bag', f['name'])
    if marca == 'skiphop' and re.search(r'Extra Straws|Bottle Bag', f['name']): inf['skiphop repuestos/bolsos de botella'] += 1; continue
    if (cl or marca == 'skiphop') and usd > MAX_CL and not botella: inf['> USD 20 (liquidación/Skip Hop)'] += 1; continue
    if not cl and marca != 'skiphop' and cat not in ('Packs de Bodies', 'Pijamas', 'Pijamas de Polar', 'Sets 2 Piezas'):
        inf['no liquidación fuera de packs/pijamas/sets'] += 1; continue
    if marca == 'skiphop':
        en = f['name']
        if not (f.get('deal') or botella):
            inf['skiphop fuera (ni oferta ni botella/vaso)'] += 1; continue
        peso = next((g for k, g in PESO_SH if re.search(k, en, re.I)), 200)
        c = costo(usd, peso); p = x900(c + 8 * COT)   # Skip Hop: ganancia USD 8 (rol gancho), precio bajo para que se vendan
        if p - c < 5 * COT: p = x900(c + 5 * COT + 600)
        if botella:   # 11/12: Patricio pidió sumar las botellas (térmicas de acero, USD 12 a 25)
            an = re.sub(r'^(Vaso con Sorbete|Botella)\s*', '', r['nombre'])
            r['nombre'] = ('Botella Térmica con Sorbete ' if re.search(r'Straw', en) else 'Botella Térmica ') + an
        r['fijo'] = str(p); r['promo'] = ''; quedan.append(r); inf['skiphop'] += 1; continue
    # 12/12 (Patricio): el precio sale SIEMPRE del costo completo (sin el 30% de FESTIVE); el 20% de la promo es aparte,
    # solo si el cliente lleva 3 productos 🔥. Antes el precio ya descontaba el 30% y la promo sumaba otro 20%.
    p, c, rol = R.regla(cat, r['nombre'], usd, COT)
    if p is None and not cl and r['code'] in PUBLICADOS_11DIC:
        # 12/12 (Patricio): "deja todos los productos". Lo que no es liquidación y con el costo completo no entra en el
        # techo queda igual, a costo completo + ganancia del rol, sin techo (si no, salían 190 productos).
        p = x900(c + R.GANANCIA[rol] * COT); inf['no liquidación por encima del techo (12/12)'] += 1
    fijo = None
    if cat == 'Packs de Bodies':
        n = R.n_pack(r['nombre'], 5); fijo = 54900 if n == 3 else (64900 if n in (4, 5) else None)   # 12/12 (Patricio): packs de 4 y de 5 a $64.900, mismo precio como siempre
    elif cat == 'Pijamas de Polar':
        fijo = 35900
    if r['code'] in R.FIJOS and (p is None or p > R.FIJOS[r['code']]): fijo = R.FIJOS[r['code']]
    if r['code'] in R.FORZADOS: fijo = R.FORZADOS[r['code']]
    c_real = costo(usd * (FESTIVE if promo else 1), {'Packs de Bodies': 60 * (R.n_pack(r['nombre'], 5)), 'Ropa interior': 30 * R.n_pack(r['nombre'], 3)}.get(cat, R.PESO.get(cat, 120)))
    def deja(precio):
        return (precio * (0.8 if promo else 1)) - c_real
    if fijo and deja(fijo) >= MIN_USD * COT: p = fijo
    elif p is None:
        inf['sale por la regla (no llega al mínimo)'] += 1; continue
    if promo and deja(p) < MIN_USD * COT:
        promo = False; inf['sin promo (no deja USD 4 con el 20%)'] += 1
    r['fijo'] = str(p); r['promo'] = '1' if promo else ''
    quedan.append(r); inf['promo' if promo else 'liquidación'] += 1

FIX = {'Spark Crudo': 'Spark Helado', 'Spark Seashell': 'Spark Caracol', 'Spark Rocket': 'Spark Cohete'}   # 'cream' de "Ice cream" no es color
for r in quedan:
    for a, b in FIX.items(): r['nombre'] = r['nombre'].replace(a, b)

cols = ['code', 'cat', 'gen', 'nombre', 'usd', 'talles', 'img', 'fijo', 'marca', 'promo']
w = csv.DictWriter(open(os.path.join(T, 'pedido11.tsv'), 'w', encoding='utf-8', newline=''), fieldnames=cols, delimiter='\t', lineterminator='\n', extrasaction='ignore')
w.writeheader(); w.writerows(quedan)
print(len(quedan), 'productos', dict(inf))
print(collections.Counter((r['marca'], r['cat']) for r in quedan).most_common(40))
