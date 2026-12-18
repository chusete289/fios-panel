#!/usr/bin/env python3
"""Regenera los datos del panel FIOS a partir de lo que la tarea nocturna descarga.

Uso:
  python3 -I tools/generar.py --raiz . [--mapa DIR] [--lineas FICHERO] [--defi FICHERO] [--estrategias FICHERO]

--mapa        carpeta con oficinas.jsonl, misiones.jsonl y motores.jsonl (db_list del «Mapa del FIOS»)
--lineas      JSON: [{"linea": "...", "variantes": n, "superan_azar": n, "z_max": x|null}, ...] + embudo
--defi        JSON del documento cuenta/defi_real de la app TradeUp ({"aportado_eur":..,"snaps":{fecha:{liquidez,tarifas}}})
--estrategias JSON: lista de filas nuevas con las columnas de data/estrategias.csv (se añaden si su «estrategia» no está)
Solo escribe en <raiz>/data/*.csv y <raiz>/data.json. No usa la red.
"""
import argparse, csv, json, os, sys, collections

def leer(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def escribir(p, cab, filas):
    with open(p, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(cab)
        for r in filas: w.writerow([r.get(c, '') if r.get(c) is not None else '' for c in cab])

def jsonl(p):
    out = []
    for l in open(p, encoding='utf-8'):
        i = l.find('{')
        if i < 0: continue
        try: out.append(json.loads(l[i:]))
        except Exception: pass
    return out

CAPA = {'inteligencia':'Inteligencia','investigacion':'Investigación','desarrollo':'Desarrollo','validacion':'Validación','gestion':'Gestión','soporte':'Soporte','aprendizaje':'Aprendizaje'}
QUE = {'inteligencia':'Lee el mundo: noticias, macro, mercados','investigacion':'Busca ideas y las convierte en reglas','desarrollo':'Programa los motores de cada estrategia','validacion':'Decide si una regla vale de verdad','gestion':'Reparte el dinero y ejecuta','soporte':'Servidor, datos, copias, impuestos','aprendizaje':'Recuerda y mejora con cada resultado'}
ORDEN = list(CAPA)
EST = {'hecho':'Hecha','parcial':'En obra','nada':'Pendiente'}
EST_M = {'papel':'En papel','examen':'En examen','real':'Dinero real','apagado':'Apagado','idea':'Idea'}

def mapa(raiz, d):
    of = [r['data'] for r in jsonl(os.path.join(d, 'oficinas.jsonl'))]
    if len(of) < 30: sys.exit('oficinas: demasiado pocas (%d), no se toca nada' % len(of))
    c = collections.defaultdict(collections.Counter)
    filas = []
    for o in sorted(of, key=lambda o: (ORDEN.index(o['capa']), o['nombre'])):
        c[o['capa']][o['estado']] += 1
        filas.append({'oficina': o['nombre'], 'capa': CAPA[o['capa']], 'estado': EST.get(o['estado'], o['estado']), 'logros': len(o.get('hecho') or []), 'falta': (o.get('falta') or [''])[0]})
    escribir(os.path.join(raiz, 'data/oficinas.csv'), ['oficina','capa','estado','logros','falta'], filas)
    escribir(os.path.join(raiz, 'data/capas.csv'), ['capa','que_hace','hechas','en_obra','pendientes','total'],
             [{'capa': CAPA[k], 'que_hace': QUE[k], 'hechas': c[k]['hecho'], 'en_obra': c[k]['parcial'], 'pendientes': c[k]['nada'], 'total': sum(c[k].values())} for k in ORDEN])
    mi = [r['data'] for r in jsonl(os.path.join(d, 'misiones.jsonl'))]
    escribir(os.path.join(raiz, 'data/fases.csv'), ['fase','nombre','tareas'],
             [{'fase': m['corto'], 'nombre': m['nombre'].replace(' fase', ' · fase').split(' · fase')[0], 'tareas': len(m.get('pasos') or [])} for m in sorted(mi, key=lambda m: m['orden'])])
    mo = [r['data'] for r in jsonl(os.path.join(d, 'motores.jsonl'))]
    previos = {r['motor']: r for r in leer(os.path.join(raiz, 'data/motores.csv'))}
    filas = [{'motor': m['nombre'], 'estado': EST_M.get(m['estado'], m['estado']), 'nota': m.get('nota', '')} for m in sorted(mo, key=lambda m: m['orden'])]
    # El MES 10:00 es un examen simulado (liga de fondeo en papel), no una cuenta real de examen.
    for f in filas:
        if f['motor'] == 'MES 10:00' and f['estado'] == 'En examen':
            f['estado'] = 'En papel'; f['nota'] = 'Examen de Topstep simulado desde el 11/12. El revisor la da por no apta.'
    nombres = {f['motor'] for f in filas}
    filas += [r for k, r in previos.items() if k not in nombres and r['estado'] == 'Dinero real']
    escribir(os.path.join(raiz, 'data/motores.csv'), ['motor','estado','nota'], filas)

def lineas(raiz, p):
    j = json.load(open(p, encoding='utf-8'))
    nombres = {'oro_segunda_hora':('Oro, segunda hora','Oro (micro MGC): entrar a una hora fija a favor del movimiento de la noche'),
               'un_tiro_mes_mnq':('Un tiro S&P / Nasdaq','S&P 500 y Nasdaq: una operación al día a una hora fija'),
               'cripto_24h':('Cripto 24 h','Bitcoin y otras: comprar tras caídas de 24 horas'),
               'rotacion_momento':('Rotación por momento','Cartera de 8 activos: quedarse con los que más suben'),
               'filtro_volatilidad':('Filtro de volatilidad','Oro 9:45 solo en días tranquilos o movidos')}
    filas = []
    for r in j['lineas']:
        n, q = nombres.get(r['linea'], (r['linea'], ''))
        filas.append({'linea': n, 'que_prueba': q, 'variantes': int(r['variantes']), 'superan_azar': int(r['superan_azar']), 'z_max': r.get('z_max') or ''})
    if sum(f['variantes'] for f in filas) < 100: sys.exit('lineas: muy pocas variantes, no se toca nada')
    escribir(os.path.join(raiz, 'data/lineas.csv'), ['linea','que_prueba','variantes','superan_azar','z_max'], filas)
    emb = leer(os.path.join(raiz, 'data/embudo.csv'))
    tot = sum(f['variantes'] for f in filas); sup = sum(f['superan_azar'] for f in filas)
    for e in emb:
        if e['etapa'] == 'Variantes medidas': e['n'] = tot
        elif e['etapa'] == 'Superan al azar': e['n'] = sup
        elif e['etapa'] == 'Pasan las 4 puertas' and j.get('puertas') is not None: e['n'] = int(j['puertas'])
        elif e['etapa'] == 'Validadas para dinero real' and j.get('validadas') is not None: e['n'] = int(j['validadas'])
    escribir(os.path.join(raiz, 'data/embudo.csv'), ['etapa','n','explicacion'], emb)

def defi(raiz, p):
    j = json.load(open(p, encoding='utf-8'))
    ap = float(j['aportado_eur']); snaps = j.get('snaps') or {}
    filas = [{'fecha': j.get('desde', '2026-12-14'), 'aportado_eur': ap, 'valor_eur': ap, 'comisiones_eur': 0}]
    for f in sorted(snaps):
        s = snaps[f]
        filas.append({'fecha': f, 'aportado_eur': ap, 'valor_eur': round(float(s['liquidez']) + float(s['tarifas']), 2), 'comisiones_eur': float(s['tarifas'])})
    escribir(os.path.join(raiz, 'data/defi.csv'), ['fecha','aportado_eur','valor_eur','comisiones_eur'], filas)

def estrategias(raiz, p):
    nuevas = json.load(open(p, encoding='utf-8'))
    ruta = os.path.join(raiz, 'data/estrategias.csv'); filas = leer(ruta)
    cab = ['tarea','estrategia','activo','resultado_usd','z','peor_caida_usd','puertas','lectura']
    hay = {f['estrategia'] for f in filas} | {f['tarea'] for f in filas}
    for n in nuevas:
        if n.get('estrategia') in hay or n.get('tarea') in hay: continue
        filas.append({c: n.get(c, '') for c in cab}); hay.add(n['estrategia'])
    escribir(ruta, cab, filas)

def empaquetar(raiz):
    data = {}
    for f in sorted(os.listdir(os.path.join(raiz, 'data'))):
        if f.endswith('.csv'):
            data[f[:-4]] = [{k: (v if v != '' else None) for k, v in r.items()} for r in leer(os.path.join(raiz, 'data', f))]
    json.dump(data, open(os.path.join(raiz, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('data.json:', {k: len(v) for k, v in data.items()})

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--raiz', default='.'); a.add_argument('--mapa'); a.add_argument('--lineas'); a.add_argument('--defi'); a.add_argument('--estrategias')
    o = a.parse_args()
    if o.mapa: mapa(o.raiz, o.mapa)
    if o.lineas: lineas(o.raiz, o.lineas)
    if o.defi: defi(o.raiz, o.defi)
    if o.estrategias: estrategias(o.raiz, o.estrategias)
    empaquetar(o.raiz)
