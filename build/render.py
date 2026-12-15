"""Genera las páginas del sitio.

Uso habitual (todo el sitio):
    python3 build/render.py
  Lee marcas.json y, para cada marca, <slug>/data.json. Genera <slug>/index.html (reporte, o página de
  "datos pendientes" si la marca aún no tiene meses) y la portada index.html en la raíz.

Uso para una sola marca:
    python3 build/render.py <slug>/data.json build/template.html <slug>/index.html
"""
import sys, json, os, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = lambda *p: os.path.join(ROOT, 'build', *p)
TOKENS = open(B('estilos_base.css')).read()
js = lambda d: json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

def render_brand(data_path, tpl_path, out_path, aviso=None, tema=None):
    d = json.load(open(data_path))
    brand, acct = html.escape(d.get('brand', '')), html.escape(d.get('account', ''))
    if d.get('months'):
        page = open(tpl_path).read().replace('__DATA__', js(d))
    else:
        page = open(B('pendiente.html')).read().replace('__TOKENS__', TOKENS).replace('__AVISO__', html.escape(
            aviso or 'Estamos preparando el reporte de esta marca. Aparecerá aquí en cuanto se carguen sus datos.'))
    page = page.replace('__BRAND__', brand).replace('__ACCOUNT__', acct).replace('__THEME__', js(tema or {})).replace('__SLUG__', os.path.basename(os.path.dirname(os.path.abspath(out_path))))
    open(out_path, 'w').write(page)
    print('ok', out_path, len(page), 'meses', len(d.get('months', {})))
    return d

def last_month(d):
    if not d.get('months'): return None
    k = sorted(d['months'])[-1]; M = d['months'][k]; t = M['tot']
    lc = [c for c in M.get('camps', []) if c['rtype'] == 'Leads']; cc = [c for c in M.get('camps', []) if c['rtype'] == 'Conversaciones']
    lr, cr = sum(c['results'] for c in lc), sum(c['results'] for c in cc)
    serie = [dict(mes=m, spend=round(d['months'][m]['tot']['spend'], 2), lead=d['months'][m]['tot']['lead'], conv=d['months'][m]['tot']['conv'])
             for m in sorted(d['months'])[-6:]]
    return dict(mes=k, parcial=M.get('partial'), spend=t['spend'], lead=t['lead'], conv=t['conv'], serie=serie,
                cpl=round(sum(c['spend'] for c in lc) / lr, 2) if lr else None,
                cpc=round(sum(c['spend'] for c in cc) / cr, 2) if cr else None)

def render_site():
    cfg = json.load(open(os.path.join(ROOT, 'marcas.json')))
    marcas, upd = [], None
    for b in cfg['marcas']:
        folder = os.path.join(ROOT, b['slug'])
        d = render_brand(os.path.join(folder, 'data.json'), B('template.html'), os.path.join(folder, 'index.html'), b.get('aviso'), b.get('tema'))
        if d.get('months') and d.get('updated'): upd = upd or d['updated']
        marcas.append(dict(slug=b['slug'], nombre=b['nombre'], cuenta=b['cuenta'], aviso=b.get('aviso'), tema=b.get('tema', {}), ultimo=last_month(d)))
    page = open(B('portada.html')).read().replace('__TOKENS__', TOKENS).replace('__SITE__', js(dict(marcas=marcas, updated=upd)))
    open(os.path.join(ROOT, 'index.html'), 'w').write(page)
    print('ok index.html (portada)', len(page))

if __name__ == '__main__':
    if len(sys.argv) >= 4: render_brand(*sys.argv[1:4])
    else: render_site()
