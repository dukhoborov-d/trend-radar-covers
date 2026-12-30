"""Обкладинки карток «Тренд-радар»: python3 cover.py cards/РРРР-ММ-ДД.json

Малює covers/<id>.jpg для кожної картки. Формат JSON — у README.md.
"""
import json, sys, html, pathlib, tempfile
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent
F = HERE / 'fonts'
T = {  # тема: фон, текст, другорядний, плашка, текст плашки, панель, рамка, доріжка, головна/друга смуга, лінія
 'light': dict(bg='#f7f3ef', fg='#141414', sub='#5e4d41', tag='#4a3628', tagfg='#f7ede3', panel='#ffffff', bd='#e4d9cf', track='#efe8e1', b1='#4a3628', b2='#b38b66', line='#d9cdc2', neg='#b5523b'),
 'dark': dict(bg='linear-gradient(100deg,#33251c 0%,#4a382b 60%,#5d4636 100%)', fg='#f7ede3', sub='#e2cdb8', tag='#f7ede3', tagfg='#3a2a20', panel='#59463a', bd='#86705f', track='#6b5647', b1='#e9c9a6', b2='#a98767', line='rgba(247,237,227,.3)', neg='#e08a6f')}
import re
def e(x): return re.sub(r'\w+(?:-\w+)+', lambda m: f'<span style="white-space:nowrap">{m[0]}</span>', html.escape(x))
def fonts():
    out = ''
    for w in (500, 600, 700, 800):
        for s, r in (('cyrillic-ext','U+0460-052F,U+1C80-1C88,U+20B4,U+2DE0-2DFF,U+A640-A69F'), ('cyrillic','U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116'), ('latin-ext','U+0100-02FF,U+20A0-20CF'), ('latin','U+0000-00FF,U+2000-206F,U+2122,U+2212,U+20AC')):
            out += f"@font-face{{font-family:M;font-weight:{w};src:url('file://{F}/montserrat-{s}-{w}-normal.woff2');unicode-range:{r}}}"
    return out
def bars(rows, t):
    pos = max([r['n'] for r in rows] + [0]); neg = max([-r['n'] for r in rows] + [0]); tot = pos + neg
    out = ''
    for i, r in enumerate(rows):
        w = abs(r['n']) / tot * 100; left = neg / tot * 100 - (w if r['n'] < 0 else 0)
        c = t['b1'] if r.get('main') else t['neg'] if r['n'] < 0 else t['b2']
        out += f"<div class=row><div class=rl><span>{e(r['label'])}</span><b>{e(r['value'])}</b></div><div class=tr><i style='left:{left}%;width:{w}%;background:{c}'></i></div></div>"
    return out
def page(c):
    t = T[c['theme']]
    deco = '' if c['theme'] == 'light' else "<svg class=d width=620 height=620 fill=none stroke='#c9a27e' stroke-opacity=.22 stroke-width=1.5>" + ''.join(f"<rect x={x} y={x} width={620-2*x} height={620-2*x} rx={r} />" for x, r in ((60,210),(100,180),(140,150),(180,115),(220,80))) + '</svg>'
    return f"""<!doctype html><meta charset=utf-8><style>{fonts()}
*{{box-sizing:border-box}}body{{margin:0}}.c{{width:1200px;height:675px;position:relative;overflow:hidden;background:{t['bg']};color:{t['fg']};font-family:M;padding:52px 64px 40px;display:flex;flex-direction:column;justify-content:space-between}}
.c>div{{position:relative}}.d{{position:absolute;right:-150px;top:-60px}}.top{{display:flex;align-items:center;gap:18px;font:600 26px M;color:{t['sub']}}}.tag{{background:{t['tag']};color:{t['tagfg']};font:700 21px M;letter-spacing:1.5px;padding:10px 20px;border-radius:99px;white-space:nowrap}}
.mid{{display:flex;align-items:center;justify-content:space-between;gap:44px}}.l{{flex:1;min-width:0}}.big{{font-weight:800;line-height:1;letter-spacing:-.035em;white-space:nowrap;display:inline-block;font-size:220px}}.cap{{font:600 34px/1.25 M;margin-top:26px;text-wrap:balance}}
.p{{width:430px;flex:none;background:{t['panel']};border:1px solid {t['bd']};border-radius:28px;padding:30px;display:flex;flex-direction:column;gap:20px}}.pt{{font:700 25px/1.25 M}}.row{{margin-bottom:14px}}.row:last-child{{margin:0}}.rl{{display:flex;justify-content:space-between;align-items:baseline;font:600 22px M;color:{t['sub']};margin-bottom:7px}}.rl b{{font:800 27px M;color:{t['fg']}}}.tr{{height:22px;border-radius:11px;background:{t['track']};position:relative;overflow:hidden}}.tr i{{position:absolute;top:0;height:100%}}
.n{{font:600 21px/1.35 M;color:{t['sub']}}}.f{{display:flex;justify-content:space-between;border-top:1.5px solid {t['line']};padding-top:16px;font:600 21px M;color:{t['sub']}}}.f b{{font-weight:800;letter-spacing:2px;color:{t['fg']}}}</style>
<div class=c>{deco}<div class=top><span class=tag>{e(c['tag'])}</span><span>{e(c['about'])}</span></div><div class=mid><div class=l><span class=big>{e(c['big'])}</span><div class=cap>{e(c['caption'])}</div></div>
<div class=p><div class=pt>{e(c['panel'])}</div><div>{bars(c['bars'], t)}</div><div class=n>{e(c['note'])}</div></div></div><div class=f><b>ТРЕНД-РАДАР</b><span>джерело: {e(c['source'])}</span></div></div>"""
def main(src):
    out = HERE / 'covers'; out.mkdir(exist_ok=True); bad = []
    with sync_playwright() as p, tempfile.TemporaryDirectory() as d:
        b = p.chromium.launch(); pg = b.new_page(viewport=dict(width=1200, height=675), device_scale_factor=1280/1200)
        for c in json.load(open(src, encoding='utf-8')):
            tmp = pathlib.Path(d) / 't.html'; tmp.write_text(page(c), encoding='utf-8'); pg.goto(f'file://{tmp}')
            ok = pg.evaluate("""async()=>{await document.fonts.ready;const b=document.querySelector('.big'),l=document.querySelector('.l');let s=220;while(b.offsetWidth>l.clientWidth&&s>90)b.style.fontSize=(--s)+'px';
            const k=[...document.querySelectorAll('.c>div')].map(x=>x.getBoundingClientRect()),t=document.querySelector('.top');
            return k.every((r,i)=>r.bottom<=675&&(!i||r.top>=k[i-1].bottom))&&b.offsetWidth<=l.clientWidth&&t.scrollWidth<=t.clientWidth&&t.offsetHeight<60&&[...document.fonts].some(f=>f.status=='loaded')}""")
            pg.screenshot(path=str(out / (c['id'] + '.jpg')), type='jpeg', quality=93)
            print(c['id'], 'OK' if ok else 'НЕ ВМІСТИЛОСЯ: скоротіть тексти')
            if not ok: bad.append(c['id'])
        b.close()
    sys.exit(1 if bad else 0)
main(sys.argv[1])
