import re,html,json,os,glob,markdown,sys
from figs import F
SITE='/home/claude/qbace-site';BASE='https://qbace.co.in'
PD='/university/general-medicine/paper-1-march-2026/';TD='/university/general-medicine/'
PDF=PD+'general-medicine-paper-1-march-2026-answers.pdf'
OFF='https://www.tnmgrmu.ac.in/wp-content/uploads/2026/07/526081_Pap-I-general-medicine-mbbs_theo.pdf'
src=open(SITE+'/blog/finding-the-decisive-clue/index.html').read()
hdr=src[src.index('<a class="skip"'):src.index('<main id="main">')]
ftr=src[src.index('<div class="cta-dock"'):]
e=html.escape
def md(s):
    s=re.sub(r'\{\{svg:(\w+)\}\}',lambda m:'\n\nFIG'+m[1]+'FIG\n\n',s)
    h=markdown.markdown(s,extensions=['tables','sane_lists'])
    h=re.sub(r'<p>FIG(\w+?)FIG</p>',lambda m:F[m[1]],h)
    h=re.sub(r'<table>\s*<thead>','<div class="utbl"><table><thead>',h).replace('</table>','</table></div>')
    h=h.replace('<th>','<th scope="col">')
    return h
def load(p):
    a,b=open(p).read().split('\n---\n',1);d=dict(l.split(': ',1) for l in a.split('\n') if ': ' in l)
    b,v=b.split('\n===viva\n');d['body']=md(b)
    d['viva']=[x.split(' :: ') for x in v.strip().split('\n')]
    d['outline']=[x.strip() for x in d['outline'].split('|')];d['refs']=[x.strip() for x in d['refs'].split(' | ')]
    assert all(len(re.findall('<th ',t))==2 for t in re.findall(r'<thead>.*?</thead>',d['body'],re.S)),p
    d['words']=len(re.sub('<[^>]+>',' ',d['body']).split());return d
Q=[load(p) for p in sorted(glob.glob('c/*.md'))]
def refs(d):return '<ul class="refs">'+''.join('<li>'+markdown.markdown(r)[3:-4]+'</li>' for r in d['refs'])+'</ul>'
def card(d,h='h1'):
    cond=' <span class="cond">(case shortened; the original wording is in the official paper)</span>' if d['no'].startswith('I.') else ''
    return f'<div class="qcard"><div class="qc-t"><p class="qc-n">Question {d["no"]} | General Medicine Paper I, March 2026</p><{h} class="qc-h">{e(d["short"])}</{h}></div><div class="qc-m"><b>{d["marks"]}</b><span>marks</span></div></div><p class="qtext">{e(d["q"])}{cond}</p>'
def viva(d):return '<h2>Viva voce</h2><dl class="viva">'+''.join(f'<dt>{e(a)}</dt><dd>{e(b)}</dd>' for a,b in d['viva'])+'</dl>'
def outline(d):return '<div class="outl"><h2>Outline of the answer</h2><ol>'+''.join(f'<li>{e(x)}</li>' for x in d['outline'])+'</ol></div>'
def page(url,title,desc,main,ld):
    u=BASE+url
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{u}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{u}">
<meta property="og:image" content="{BASE}/og-image.png">
<meta property="og:type" content="article">
<link rel="icon" href="/logo.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=Schibsted+Grotesk:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/site.css">
<link rel="stylesheet" href="/university/university.css">
<script type="application/ld+json">{json.dumps(ld)}</script>
<script src="/meta-pixel.js" async></script>
</head>
<body>
{hdr}<main id="main">
{main}
</main>
{ftr}'''
def w(url,s):
    p=SITE+url+'index.html';os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'w').write(s)
CR='<nav class="crumbs"><a href="/university/">University papers</a>'
after='<section class="after"><h2>Practise the same topics as NEET PG questions.</h2><p>Complete modules, free, with an explanation after every question.</p><p><a class="btn btn-blue" href="/practice/">Open the free modules</a></p></section>'
def ld(t,url):return {"@context":"https://schema.org","@type":"Article","headline":t,"datePublished":"2026-12-27","author":{"@type":"Person","name":"Dr Ilango Sethu"},"publisher":{"@type":"Organization","name":"QBace"},"mainEntityOfPage":BASE+url}
for i,d in enumerate(Q):
    url=TD+d['slug']+'/'
    nav='<nav class="pn" aria-label="Questions">'+(f'<a href="{TD}{Q[i-1]["slug"]}/"><span>Previous</span>{e(Q[i-1]["title"])}</a>' if i else '<span></span>')+(f'<a class="nx" href="{TD}{Q[i+1]["slug"]}/"><span>Next</span>{e(Q[i+1]["title"])}</a>' if i<11 else '')+'</nav>'
    m=f'''<article class="wrap page uni">
{CR}<span class="sep">/</span><a href="{PD}">General Medicine Paper I, March 2026</a><span class="sep">/</span><span>Question {d["no"]}</span></nav>
{card(d)}
{outline(d)}
<div class="ans">{d["body"]}</div>
<div class="ans">{viva(d)}<h2>References</h2>{refs(d)}<p class="src">Examination: The Tamil Nadu Dr. M.G.R. Medical University, Third Professional MBBS Part II, March 2026, Q.P. Code 526081. The answer is written by QBace and is not an official answer key. For examination study only.</p></div>
{nav}
<p><a class="btn btn-line" href="{PD}">All questions in this paper</a></p>
{after}
</article>'''
    w(url,page(url,f'{d["title"]}: {d["marks"]}-mark university answer | QBace',d['desc'],m,ld(d['title'],url)))
def item(d):return f'<li><a href="{TD}{d["slug"]}/"><span class="mk">{d["marks"]} marks</span><b>{e(d["q"] if d["marks"]=="5" else d["short"])}</b>'+(f'<span class="cs">{e(d["q"])}</span>' if d["marks"]=="15" else '')+'<span class="ol">'+e(', '.join(d['outline']))+'</span><span class="go">Read the answer</span></a></li>'
t='General Medicine Paper I, March 2026: questions with answers'
meta='''<dl class="pmeta2"><div><dt>University</dt><dd>The Tamil Nadu Dr. M.G.R. Medical University</dd></div><div><dt>Examination</dt><dd>MBBS Third Professional Part II</dd></div><div><dt>Q.P. Code</dt><dd>526081</dd></div><div><dt>Time and marks</dt><dd>Three hours, 100 marks (80 theory and 20 MCQs)</dd></div></dl>'''
m=f'''<article class="wrap page uni">
{CR}<span class="sep">/</span><span>General Medicine Paper I, March 2026</span></nav>
<h1>{t}</h1>
<p class="intent">All 12 theory questions, each with a complete model answer, diagram, viva questions and references.</p>
{meta}
<p class="dl"><a class="btn btn-blue" href="{PDF}" download>Download all answers (PDF)</a> <a class="btn btn-line" href="{OFF}" rel="noopener">Official question paper</a></p>
<h2 class="sec">I. Elaborate on <span>2 x 15 = 30 marks</span></h2>
<ol class="qs">{''.join(item(d) for d in Q[:2])}</ol>
<h2 class="sec">II. Write notes on <span>10 x 5 = 50 marks</span></h2>
<ol class="qs">{''.join(item(d) for d in Q[2:])}</ol>
<p class="src">The official PDF contains several sessions; the March 2026 paper is on page 7. The answers are written by QBace and are not an official answer key. The 20 MCQs are not included here.</p>
{after}
</article>'''
w(PD,page(PD,'TN Dr. M.G.R. Medical University General Medicine Paper I March 2026: Questions with Answers | QBace','MBBS Third Professional Part II, General Medicine Paper I, March 2026 (Q.P. Code 526081): all 12 theory questions with detailed model answers, diagrams and a free PDF.',m,ld(t,PD)))
U='/university/'
m=f'''<article class="wrap page uni"><h1>University question papers with answers</h1>
<p class="intent">MBBS theory papers of The Tamil Nadu Dr. M.G.R. Medical University, answered question by question.</p>
<h2 class="sec">General Medicine</h2>
<div class="modlist"><a class="modcard" href="{PD}"><b>Paper I, March 2026</b><p>MBBS Third Professional Part II. 12 theory questions, 80 marks.</p><span class="n">Questions, answers and PDF</span></a></div>
<h2 class="sec">Topics answered</h2><ul class="tops">{''.join(f'<li><a href="{TD}{d["slug"]}/">{e(d["title"])}</a></li>' for d in sorted(Q,key=lambda d:d["title"]))}</ul>
{after}</article>'''
w(U,page(U,'MBBS University Question Papers with Answers, TN Dr. M.G.R. Medical University | QBace','MBBS university question papers of The Tamil Nadu Dr. M.G.R. Medical University with detailed model answers, diagrams and free PDF downloads.',m,{"@context":"https://schema.org","@type":"CollectionPage","name":"University question papers with answers","url":BASE+U}))
css=open('university.css').read();open(SITE+'/university/university.css','w').write(css)
# print
pr=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>General Medicine Paper I, March 2026: answers</title><style>:root{{--ink:#14213D;--ink-soft:#4A5872;--line:#D9E1EE;--white:#fff;--paper:#F6F8FC;--blue:#0052CC;--sans:Arial,sans-serif;--serif:Arial,sans-serif}}*{{box-sizing:border-box}}body{{font:11.5pt/1.45 Arial,sans-serif;color:#14213D;margin:0}}{css}
.uni .qcard,.uni .utbl th{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}*{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}.q1{{break-before:page}}.ans p,.ans li,.utbl td,.utbl th{{font-size:11pt!important;line-height:1.42!important}}.ans h2{{font-size:14pt!important;break-after:avoid;margin:16pt 0 6pt!important}}.ans h3{{font-size:12pt!important;break-after:avoid}}.utbl tr,.fig,.qcard,.viva dt{{break-inside:avoid}}.viva dt{{break-after:avoid}}.fig svg{{max-height:270px}}.ans p:has(>strong:only-child){{break-after:avoid}}.ans li{{break-inside:avoid}}.cover h1{{font-size:26pt;line-height:1.15;margin:30pt 0 10pt}}.cover ol{{padding-left:22pt}}.cover li{{margin:5pt 0}}a{{color:inherit}}</style></head><body class="uni"><section class="cover"><p style="font-weight:700;color:#006AFF;font-size:16pt">QBace</p><h1>{t}</h1><p>The Tamil Nadu Dr. M.G.R. Medical University. MBBS Third Professional Part II. Q.P. Code 526081. Three hours, 100 marks (80 theory and 20 MCQs).</p><h2>I. Elaborate on (2 x 15 = 30)</h2><ol>{''.join(f'<li>{e(d["q"])}</li>' for d in Q[:2])}</ol><h2>II. Write notes on (10 x 5 = 50)</h2><ol>{''.join(f'<li>{e(d["q"])}</li>' for d in Q[2:])}</ol><p class="src">Questions: The Tamil Nadu Dr. M.G.R. Medical University. The two case histories in section I are shortened. The answers are written by QBace and are not an official answer key. For examination study only. More papers: qbace.co.in/university</p></section>{''.join(f'<section class="q1">{card(d,"h1")}<div class="ans">{d["body"]}{viva(d)}<h2>References</h2>{refs(d)}</div></section>' for d in Q)}</body></html>'''
open('print.html','w').write(pr)
# sitemap + homepage
sm=open(SITE+'/sitemap.xml').read();sm=re.sub(r'  <url><loc>https://qbace.co.in/university/.*?</url>\n','',sm)
sm=sm.replace('</urlset>',''.join(f'  <url><loc>{BASE}{u}</loc><lastmod>2026-12-27</lastmod><priority>{p}</priority></url>\n' for u,p in [(U,'0.9'),(PD,'0.9')]+[(TD+d['slug']+'/','0.8') for d in Q])+'</urlset>');open(SITE+'/sitemap.xml','w').write(sm)
ix=open(SITE+'/index.html').read()
if '/university/' not in ix:
    k='          <li><strong>PharmPro</strong>';assert ix.count(k)==1
    ix=ix.replace(k,'          <li><a href="/university/"><strong>University papers with answers</strong></a><span>MBBS theory questions of the TN Dr. M.G.R. Medical University, with detailed model answers and a free PDF.</span></li>\n'+k);open(SITE+'/index.html','w').write(ix)
print([(d['no'],d['words']) for d in Q],sum(d['words'] for d in Q))
