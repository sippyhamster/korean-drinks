#!/usr/bin/env python3
"""음료마다 링크를 보낼 때 뜨는 그림(assets/share/음료id.jpg)을 만듭니다. playwright 가 필요합니다.
사용법: python3 tools/share.py [음료id ...]"""
import glob, html, json, os, sys
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
items = [json.load(open(f, encoding="utf-8")) for g in ("drinks", "sul") for f in sorted(glob.glob(f"{R}/data/{g}/*.json"))]
e = html.escape
CSS = f"""@font-face{{font-family:Jua;src:url(file://{R}/assets/fonts/jua-latin.woff2);unicode-range:U+0-FF,U+2000-206F}}
@font-face{{font-family:Jua;src:url(file://{R}/assets/fonts/jua-korean.woff2);unicode-range:U+1100-11FF,U+3130-318F,U+AC00-D7A3}}
*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;overflow:hidden;position:relative;font-family:Jua;color:#fff;background:radial-gradient(ellipse 60% 85% at 76% 50%,#9a4ad8,#7a2cc8 40%,transparent 82%) #2a1560}}
.t{{position:absolute;left:64px;top:0;width:590px;height:630px;display:flex;flex-direction:column;justify-content:center;gap:16px}}
h1,h2{{font-weight:400;line-height:1.06;-webkit-text-stroke:.17em #4a1a8c;paint-order:stroke fill;stroke-linejoin:round}}
h1 span,h2{{white-space:nowrap}}h2{{align-self:flex-start;color:#ffdf3a}}p{{font-size:36px;line-height:1.25;margin-top:8px}}
.pic{{position:absolute;right:52px;top:50px;width:530px;height:530px;border-radius:50%;border:14px solid #fff;object-fit:cover;box-shadow:0 14px 40px #0006}}
.me{{position:absolute;right:28px;bottom:20px;width:150px;height:150px;border-radius:50%;border:9px solid #fff;object-fit:cover}}
.age{{display:inline-block;margin-right:16px;padding:4px 20px 2px;border-radius:99px;background:#ffdf3a;color:#2a1560;font-size:32px}}"""
with sync_playwright() as p:
    b = p.chromium.launch(); page = b.new_page(viewport={"width": 1200, "height": 630})
    tmp = f"{R}/assets/share/_.html"
    for d in items:
        if sys.argv[1:] and d["id"] not in sys.argv[1:]:
            continue
        en, ko = d["name"]["en"].split(" (")[0], d["name"]["ko"].split(" (")[0]
        open(tmp, "w", encoding="utf-8").write(f'<meta charset=utf-8><style>{CSS}</style><div class=t><h1>{" ".join(f"<span>{e(w)}</span>" for w in en.split())}</h1><h2 lang=ko>{e(ko)}</h2><p>{"<span class=age>19+</span>" if d.get("adult") else ""}{e(d["kind"]["en"])}</p></div>'
            f'<img class=pic src="file://{R}/assets/photos/{d["id"]}.jpg"><img class=me src="file://{R}/assets/sippy.jpg">')
        page.goto("file://" + tmp)
        page.evaluate("""async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()));
          for(const [s,m] of [['h1',104],['h2',112]]){const x=document.querySelector(s);let z=m;x.style.fontSize=z+'px';const w=()=>s=='h2'?x.offsetWidth:Math.max(...[...x.children].map(c=>c.offsetWidth));while((w()>525||x.offsetHeight>z*2.3)&&z>46){z-=3;x.style.fontSize=z+'px'}}}""")
        page.screenshot(path=f'{R}/assets/share/{d["id"]}.jpg', type="jpeg", quality=84)
    os.remove(tmp)
