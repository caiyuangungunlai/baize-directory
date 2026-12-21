#!/usr/bin/env python3
"""BAIZE Directory - niche directory site generator (stdlib only).
Commands: demo | score | build | estimate | plan | serve
"""
import argparse, csv, html, json, re, sys
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).parent
SAMPLE = [
 {"name":"Example AI Writer","slug":"example-ai-writer","category":"AI写作","url":"https://example.com","price":"$19/月起","free":"有免费版","desc":"示例条目：替换为真实测评，写清适用人群、优缺点、实测任务。","tags":"写作,SEO","affiliate":"","sponsored":False,"score":82},
 {"name":"Example SEO Tool","slug":"example-seo-tool","category":"SEO","url":"https://example.org","price":"$29/月起","free":"14天试用","desc":"示例条目：关键词与竞品分析，须披露联盟链接。","tags":"SEO,关键词","affiliate":"","sponsored":True,"score":78},
]

def slugify(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-') or 'item'
def esc(s): return html.escape(str(s))

def niche_score(search, competition, payers, affiliate, update):
    # each 0-10; competition inverse
    total = search*2.5 + (10-competition)*2 + payers*2.5 + affiliate*2 + (10-update)*1
    verdict = "值得做窄切口" if total>=70 else "先验证关键词与付费方" if total>=50 else "不建议，换垂类"
    return round(total,1), verdict

def estimate(visitors, ctr, conv, commission, featured=0):
    clicks=visitors*ctr; sales=clicks*conv; rev=sales*commission+featured
    return {"visitors":visitors,"clicks":round(clicks),"sales":round(sales,1),"affiliate_rev":round(sales*commission,2),"featured":featured,"total_hypothesis":round(rev,2),"note":"假设测算，非收入承诺"}

def load(path):
    p=Path(path)
    if p.suffix=='.json': return json.loads(p.read_text(encoding='utf-8'))
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))

def build(listings, out, title="BAIZE Directory｜白泽垂直目录站", base="https://example.com"):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    cats=sorted({x.get('category','未分类') for x in listings})
    cards=""
    for x in sorted(listings,key=lambda z:-float(z.get('score',0) or 0)):
        badge='<span class="badge">Sponsored 推广</span>' if str(x.get('sponsored')).lower() in ('true','1','yes') else ''
        link=x.get('affiliate') or x.get('url','#')
        rel='sponsored nofollow noopener' if x.get('affiliate') else 'noopener'
        cards+=f'<article class="card" data-cat="{esc(x.get("category",""))}"><h3>{esc(x["name"])} {badge}</h3><p>{esc(x.get("desc",""))}</p><p>分类：{esc(x.get("category",""))}｜价格：{esc(x.get("price",""))}｜免费：{esc(x.get("free",""))}｜评分：{esc(x.get("score",""))}</p><a href="{esc(link)}" rel="{rel}" target="_blank">官网/详情</a> <a href="{slugify(x.get("slug") or x["name"])}.html">评测页</a> <a href="alternatives-{slugify(x.get("slug") or x["name"])}.html">替代品</a></article>'
        detail=f"""<!doctype html><html lang=zh><meta charset=utf-8><title>{esc(x['name'])} 评测 - {esc(title)}</title><meta name=description content="{esc(x.get('desc',''))}"><script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"SoftwareApplication","name":x['name'],"applicationCategory":x.get('category',''),"offers":{"@type":"Offer","price":x.get('price','')}},ensure_ascii=False)}</script><body><h1>{esc(x['name'])}</h1><p>{esc(x.get('desc',''))}</p><h2>适合谁 / 不适合谁</h2><p>用真实任务实测后填写，禁止只改写厂商文案。</p><h2>价格与免费版</h2><p>{esc(x.get('price',''))}；{esc(x.get('free',''))}</p><p>联盟披露：本站可能通过链接获得佣金，不影响评测结论。推广位会标注 Sponsored。</p><a href="index.html">返回目录</a></body></html>"""
        (out/f"{slugify(x.get('slug') or x['name'])}.html").write_text(detail,encoding='utf-8')
        alts=[y for y in listings if y is not x and y.get('category')==x.get('category')]
        alt_html="".join(f'<li><a href="{slugify(y.get("slug") or y["name"])}.html">{esc(y["name"])}</a> - {esc(y.get("desc",""))}</li>' for y in alts) or "<li>暂无同类，补充真实竞品后再发布。</li>"
        (out/f"alternatives-{slugify(x.get('slug') or x['name'])}.html").write_text(f"<!doctype html><html lang=zh><meta charset=utf-8><title>{esc(x['name'])} Alternatives 替代品</title><body><h1>{esc(x['name'])} 替代品对比</h1><ul>{alt_html}</ul><a href=index.html>返回</a></body></html>",encoding='utf-8')
    catbtn="".join(f'<button onclick="filterCat(\'{esc(c)}\')">{esc(c)}</button>' for c in cats)
    index=f"""<!doctype html><html lang=zh><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name=description content="垂直目录：严选、真实评测、对比与替代品。"><style>body{{font-family:system-ui;background:#FAF6EE;color:#2B2620;max-width:960px;margin:auto;padding:24px}}.card{{background:#fff;border:1px solid #e5d9bd;border-radius:14px;padding:16px;margin:12px 0}}.badge{{color:#B28D3E;font-size:12px}}button,input{{padding:8px;margin:4px}}</style><h1>{esc(title)}</h1><p>借AI之翼，立财富之基，守修行之魂。严选垂直目录，不堆薄内容；推广标注 Sponsored，联盟链接披露。</p><input id=q placeholder="搜索工具/关键词" oninput="search()">{catbtn}<button onclick="filterCat('')">全部</button><div id=list>{cards}</div><h2>提交收录</h2><p>免费基础收录需人工审核；付费推广/快审不保证排名、流量与收入。联系：https://afdian.com/a/opcbaize</p><script>function search(){{let q=document.getElementById('q').value.toLowerCase();document.querySelectorAll('.card').forEach(c=>c.style.display=c.innerText.toLowerCase().includes(q)?'':'none')}}function filterCat(cat){{document.querySelectorAll('.card').forEach(c=>c.style.display=!cat||c.dataset.cat==cat?'':'none')}}</script></body></html>"""
    (out/'index.html').write_text(index,encoding='utf-8')
    urls=[f"{base}/"]+[f"{base}/{slugify(x.get('slug') or x['name'])}.html" for x in listings]+[f"{base}/alternatives-{slugify(x.get('slug') or x['name'])}.html" for x in listings]
    (out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{esc(u)}</loc></url>' for u in urls)+'</urlset>',encoding='utf-8')
    (out/'robots.txt').write_text(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n",encoding='utf-8')
    (out/'llms.txt').write_text(f"# {title}\n> 垂直严选目录，真实评测与替代品对比。\n"+"\n".join(f"- {x['name']}: {base}/{slugify(x.get('slug') or x['name'])}.html - {x.get('desc','')}" for x in listings),encoding='utf-8')
    return out

def main():
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd')
    sub.add_parser('demo'); sub.add_parser('plan')
    s=sub.add_parser('score'); [s.add_argument(f'--{k}',type=float,default=5) for k in ('search','competition','payers','affiliate','update')]
    b=sub.add_parser('build'); b.add_argument('--input',default=''); b.add_argument('--out',default='site'); b.add_argument('--title',default='BAIZE Directory｜白泽垂直目录站'); b.add_argument('--base',default='https://example.com')
    e=sub.add_parser('estimate'); e.add_argument('--visitors',type=float,default=10000); e.add_argument('--ctr',type=float,default=0.05); e.add_argument('--conv',type=float,default=0.02); e.add_argument('--commission',type=float,default=20); e.add_argument('--featured',type=float,default=0)
    v=sub.add_parser('serve'); v.add_argument('--port',type=int,default=8770)
    a=ap.parse_args()
    if a.cmd=='score': print(niche_score(a.search,a.competition,a.payers,a.affiliate,a.update))
    elif a.cmd=='estimate': print(json.dumps(estimate(a.visitors,a.ctr,a.conv,a.commission,a.featured),ensure_ascii=False,indent=2))
    elif a.cmd=='plan': print("7天:选垂类+30条真实评测+上线\n30天:100条+对比/替代页+联盟\n90天:看搜索词淘汰薄页,卖推广位/榜单,建邮件/TG私域")
    elif a.cmd=='serve':
        build(SAMPLE,ROOT/'site'); print(f"http://127.0.0.1:{a.port}/site/")
        HTTPServer(('127.0.0.1',a.port),SimpleHTTPRequestHandler).serve_forever()
    else:
        listings=load(a.input) if getattr(a,'input','') else SAMPLE
        out=build(listings, getattr(a,'out','site'), getattr(a,'title','BAIZE Directory｜白泽垂直目录站'), getattr(a,'base','https://example.com'))
        print(f"built {out}/index.html listings={len(listings)}")
if __name__=='__main__': main()
