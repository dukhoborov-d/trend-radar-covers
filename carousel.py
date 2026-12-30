"""Каруселі «Тренд-радар»: python3 carousel.py carousels/<id>.json [тека]

Версії: li (LinkedIn: 4:5 PNG + PDF), biz (Instagram, Facebook, YouTube: 4:5), tiktok (9:16).
Слайд із полем only потрапляє лише в li або biz/tiktok. У тексті: | перенос, || новий абзац, [ ] акцент.
"""
import json, sys, pathlib, html, re
from playwright.sync_api import sync_playwright
HERE=pathlib.Path(__file__).resolve().parent; F=HERE/'fonts'
T={'light':dict(bg='#f7f3ef',fg='#141414',sub='#6b5647',on='#c2592f',ln='#4a3628',lo='.10',mid='#e3b49b'),
   'dark':dict(bg='linear-gradient(135deg,#2b1f17,#4a382b 70%,#5d4636)',fg='#fbf3ea',sub='#d9c1a9',on='#f2a65a',ln='#c9a27e',lo='.20',mid='#8a6a4c')}
R={'cyrillic':'U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116','latin':'U+0000-00FF,U+2000-206F,U+2122,U+2190-2193,U+2212,U+20AC'}
FONTS=''.join(f"@font-face{{font-family:M;font-weight:{w};src:url('file://{F}/montserrat-{s}-{w}-normal.woff2');unicode-range:{u}}}" for w in(500,600,700,800) for s,u in R.items())
def e(x): return html.escape(x,quote=False).replace('[','<em>').replace(']','</em>').replace('||','<i></i>').replace('|','<br>')
def nb(x): return re.sub(r'(?<![\w\u2019\'])([А-Яа-яІіЇїЄєҐґ]{1,2}) ',lambda m:m[1]+'\u00a0',re.sub(r'(\d) (млрд|грн|з)\b','\\1\u00a0\\2',x)).replace('млрд грн','млрд\u00a0грн')
def slide(c,s,i,n,W,H):
    t=T[s.get('theme',c['theme'])]; tall=H>1500
    pad='230px 150px 400px 84px' if tall else '76px 84px 76px'
    deco=f"<svg class=d width=900 height=900 fill=none stroke='{t['ln']}' stroke-opacity={t['lo']} stroke-width=3>"+''.join(f"<rect x={x} y={x} width={900-2*x} height={900-2*x} rx={(900-2*x)*.42:.0f} />" for x in range(20,400,62))+"</svg>"
    b=''
    if s.get('big'): b+=f"<div class=big>{e(nb(s['big']))}</div>"
    b+=f"<div class='h {'cv' if s.get('cover') else 'hb' if s.get('big') else ''}'>{e(nb(s['h']))}</div>"
    if s.get('dots'):
        a,m=s['dots']; b+="<div class=dots>"+''.join(f"<b class={'a' if k<a else 'm' if k<m else 'o'}></b>" for k in range(30))+"</div>"
    if s.get('rows'): b+=''.join(f"<div class=row><div class=n>{e(x)}</div><div class=l>{e(nb(y))}</div></div>" for x,y in s['rows'])
    if s.get('p'): b+=f"<div class=p>{e(nb(s['p']))}</div>"
    if s.get('cta'): b+=f"<div class=cta>{e(nb(s['cta']))}</div>"
    foot=f"<span>{e(nb(s.get('src','')))}</span>"+("<span class=ar>→</span>" if i<n else '')
    return f"""<section style="width:{W}px;height:{H}px;background:{t['bg']};color:{t['fg']};padding:{pad};--on:{t['on']};--sub:{t['sub']};--mid:{t['mid']};--ln:{t['ln']}">{deco}<div class=top><span>{e(c['tag'])}</span><span>{i}/{n}</span></div><div class=body>{b}</div><div class=foot>{foot}</div></section>"""
CSS=FONTS+"""*{box-sizing:border-box}body{margin:0}section{position:relative;overflow:hidden;font-family:M;display:flex;flex-direction:column;justify-content:space-between;break-after:page}section:last-child{break-after:auto}
section>div{position:relative}.d{position:absolute;right:-420px;top:-420px}.top{font:700 34px M;color:var(--sub);display:flex;justify-content:space-between}
.big{font:800 236px/.95 M;letter-spacing:-.045em;color:var(--on);white-space:nowrap;margin-left:-8px;width:max-content}.h{font:800 82px/1.1 M;letter-spacing:-.022em;text-wrap:balance}.hb{font-size:64px;margin-top:30px}.cv{font-size:128px;line-height:1.08;width:max-content}
em{font-style:normal;color:var(--on)}i{display:block;height:28px}.p{font:500 42px/1.4 M;margin-top:44px;text-wrap:pretty}.row{border-top:3px solid color-mix(in srgb,var(--ln) 35%,transparent);margin-top:38px;padding-top:30px;display:flex;gap:36px;align-items:center}.n{font:800 118px/1 M;letter-spacing:-.04em;color:var(--on);min-width:330px;white-space:nowrap}.l{font:600 40px/1.3 M}
.dots{display:grid;grid-template-columns:repeat(10,56px);gap:20px;margin-top:44px}.dots b{width:56px;height:56px;border-radius:20px}.a{background:var(--on)}.m{background:var(--mid)}.o{border:3px solid color-mix(in srgb,var(--ln) 40%,transparent)}
.cta{margin-top:52px;border-top:3px solid color-mix(in srgb,var(--ln) 35%,transparent);padding-top:36px;font:700 44px/1.4 M}.foot{font:600 30px/1.3 M;color:var(--sub);display:flex;justify-content:space-between;align-items:flex-end;min-height:60px}.ar{font:700 60px/1 M;color:var(--on)}"""
def main(src,out):
    c=json.load(open(src,encoding='utf-8')); out=pathlib.Path(out)/c['id']; bad=0
    with sync_playwright() as p:
        try: b=p.chromium.launch()
        except Exception: b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for v,W,H in (('li',1080,1350),('biz',1080,1350),('tiktok',1080,1920)):
            ss=[s for s in c['slides'] if s.get('only') in (None,'li' if v=='li' else 'biz')]; d=out/v; d.mkdir(parents=True,exist_ok=True)
            f=d/'t.html'; f.write_text(f"<!doctype html><html lang=uk><meta charset=utf-8><title>{html.escape(c['title'])}</title><style>@page{{size:{W}px {H}px;margin:0}}{CSS}</style>"+''.join(slide(c,s,i+1,len(ss),W,H) for i,s in enumerate(ss)),encoding='utf-8')
            pg=b.new_page(viewport=dict(width=W,height=H)); pg.goto(f'file://{f}')
            r=pg.evaluate("""async()=>{await document.fonts.ready;return [...document.querySelectorAll('section')].map(s=>{const q=x=>s.querySelector(x),cs=getComputedStyle(s),w=s.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight);
              const B=s.querySelector('.big,.cv');if(B){let z=parseFloat(getComputedStyle(B).fontSize);while(B.offsetWidth>w&&z>70)B.style.fontSize=(--z)+'px'}
              const g=()=>Math.min(q('.body').offsetTop-q('.top').offsetTop-q('.top').offsetHeight,q('.foot').offsetTop-q('.body').offsetTop-q('.body').offsetHeight);
              const h=q('.h');let z=parseFloat(getComputedStyle(h).fontSize);while(g()<24&&z>54)h.style.fontSize=(--z)+'px';
              return {gap:Math.round(g()),h:z,ok:g()>=24&&[...s.querySelectorAll('.body *')].every(x=>x.scrollWidth<=w+12)}})}""")
            for i,(x,el) in enumerate(zip(r,pg.query_selector_all('section'))):
                el.screenshot(path=str(d/f'{i+1:02}.png')); bad+=not x['ok']; print(v,i+1,'OK' if x['ok'] else 'НЕ ВМІСТИЛОСЯ',x)
            if v=='li': pg.pdf(path=str(out/f"{c['id']}-linkedin.pdf"),width=f'{W}px',height=f'{H}px',print_background=True)
            f.unlink(); pg.close()
        b.close()
    sys.exit(1 if bad else 0)
main(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else HERE/'out')
