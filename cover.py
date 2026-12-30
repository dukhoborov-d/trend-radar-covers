"""Обкладинки карток «Тренд-радар»: python3 cover.py cards/РРРР-ММ-ДД.json

Малює covers/<id>.jpg (1280×853) для кожної картки. Поля й правила — у README.md.
"""
import html, json, re, sys, tempfile, pathlib
from playwright.sync_api import sync_playwright
HERE=pathlib.Path(__file__).resolve().parent; F=HERE/'fonts'
T={'light':dict(bg='#f7f3ef',fg='#141414',sub='#6b5647',on='#c2592f',ln='#4a3628'),'dark':dict(bg='linear-gradient(120deg,#2b1f17,#4a382b 70%,#5d4636)',fg='#fbf3ea',sub='#d9c1a9',on='#f2a65a',ln='#c9a27e')}
R={'cyrillic':'U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116','latin':'U+0000-00FF,U+2000-206F,U+2122,U+2212,U+20AC'}
FONTS=''.join(f"@font-face{{font-family:M;font-weight:{w};src:url('file://{F}/montserrat-{s}-{w}-normal.woff2');unicode-range:{u}}}" for w in(700,800) for s,u in R.items())
def e(x): return re.sub(r'\w+(?:-\w+)+',lambda m:f'<span style="white-space:nowrap">{m[0]}</span>',html.escape(x)).replace('[','<em>').replace(']','</em>').replace('|','<br>')
def page(c):
    t=T[c['theme']]
    deco=f"<svg class=d width=900 height=900 fill=none stroke='{t['ln']}' stroke-opacity={'.10' if c['theme']=='light' else '.20'} stroke-width=3>"+''.join(f"<rect x={x} y={x} width={900-2*x} height={900-2*x} rx={(900-2*x)*.42:.0f} />" for x in range(20,400,62))+"</svg>"
    big=f"<div class=big>{e(c['big'])}</div>" if c.get('big') else ''
    return f"""<!doctype html><meta charset=utf-8><style>{FONTS}*{{box-sizing:border-box}}body{{margin:0}}.c{{width:1200px;height:800px;position:relative;overflow:hidden;background:{t['bg']};color:{t['fg']};font-family:M;padding:54px 64px 62px;display:flex;flex-direction:column;justify-content:space-between}}.c>div{{position:relative}}
.d{{position:absolute;right:-330px;top:-330px}}.r{{font:700 40px M;color:{t['sub']}}}.big{{font:800 {290}px/.92 M;letter-spacing:-.045em;white-space:nowrap;color:{t['on']};margin-left:-10px;width:max-content}}.h{{font:800 {140 if not big else 96}px/1.1 M;letter-spacing:-.022em;margin-top:{34 if big else 0}px;width:max-content}}em{{font-style:normal;color:{t['on']}}}</style>
<div class=c>{deco}<div class=r>{e(c['tag'])}</div><div>{big}<div class=h>{e(c['text'])}</div></div></div>"""
def main(src):
    out = HERE / 'covers'; out.mkdir(exist_ok=True); bad = 0
    with sync_playwright() as p, tempfile.TemporaryDirectory() as d:
        b = p.chromium.launch(); pg = b.new_page(viewport=dict(width=1200, height=800), device_scale_factor=1280/1200)
        for c in json.load(open(src, encoding='utf-8')):
            f = pathlib.Path(d) / 't.html'; f.write_text(page(c), encoding='utf-8'); pg.goto(f'file://{f}')
            r = pg.evaluate("""async()=>{await document.fonts.ready;const q=s=>document.querySelector(s),fit=(x,min)=>{let s=parseFloat(getComputedStyle(x).fontSize);while(x.offsetWidth>1072&&s>min)x.style.fontSize=(--s)+'px';return s};
            const B=q('.big'),H=q('.h');const bs=B?fit(B,180):0;let hs=fit(H,60);const k=()=>H.parentNode.getBoundingClientRect().top-q('.r').getBoundingClientRect().bottom;while(k()<18&&hs>60)H.style.fontSize=(--hs)+'px';
            return {big:bs,text:hs,ok:k()>=18&&H.offsetWidth<=1072&&(!B||B.offsetWidth<=1080)&&[...document.fonts].some(f=>f.status=='loaded')}}""")
            pg.screenshot(path=str(out / (c['id'] + '.jpg')), type='jpeg', quality=93)
            print(c['id'], 'OK' if r['ok'] else 'НЕ ВМІСТИЛОСЯ: скоротіть фразу', r); bad += not r['ok']
        b.close()
    sys.exit(1 if bad else 0)
main(sys.argv[1])
