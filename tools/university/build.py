import re,html,json,os,glob,markdown,sys
from figs import F
SITE='/home/claude/qbace-site';BASE='https://qbace.co.in'
TD='/university/general-medicine/'
U0='https://www.tnmgrmu.ac.in/wp-content/uploads/2026/07/'
PAPERS=[dict(dir='c1',no='I',code='526081',url=TD+'paper-1-march-2026/',pdf='general-medicine-paper-1-march-2026-answers.pdf',off=U0+'526081_Pap-I-general-medicine-mbbs_theo.pdf',pg='page 7',
 secs=[('I. Elaborate on','2 x 15 = 30 marks',0,2),('II. Write notes on','10 x 5 = 50 marks',2,12)]),
 dict(dir='c2',no='II',code='526082',url=TD+'paper-2-march-2026/',pdf='general-medicine-paper-2-march-2026-answers.pdf',off=U0+'526082_Pap-II-general-medicine-mbbs_theo.pdf',pg='pages 7 and 8',
 secs=[('Section A. I. Elaborate on','1 x 15 = 15 marks',0,1),('Section A. II. Write notes on','5 x 5 = 25 marks',1,6),('Section B. I. Elaborate on','1 x 15 = 15 marks',6,7),('Section B. II. Write notes on','5 x 5 = 25 marks',7,12)])]
for p in PAPERS:p.update(sub='General Medicine',td=TD)
SD='/university/general-surgery/'
PAPERS.append(dict(dir='s1',no='I',code='526083',sub='General Surgery',td=SD,url=SD+'paper-1-march-2026/',pdf='general-surgery-paper-1-march-2026-answers.pdf',off=U0+'526083_Pap-I-general-surgery-mbbs_theo.pdf',pg='page 5',
 secs=[('I. Essay','2 x 15 = 30 marks',0,2),('II. Write short notes on','10 x 5 = 50 marks',2,12)]))
for p in PAPERS:p['t']=f'{p["sub"]} Paper {p["no"]}, March 2026'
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
for p in PAPERS:p['Q']=[load(f) for f in sorted(glob.glob(p['dir']+'/*.md'))]
def refs(d):return '<ul class="refs">'+''.join('<li>'+markdown.markdown(r)[3:-4]+'</li>' for r in d['refs'])+'</ul>'
def qhtml(d):
    p=[x.strip() for x in d['q'].split('||')]
    o=f'<p>{e(p[0])}</p>'
    if len(p)==2:o+=f'<p>{e(p[1])}</p>'
    elif len(p)>2:o+='<ol type="a">'+''.join(f'<li>{e(x)}</li>' for x in p[1:])+'</ol>'
    return o
def qflat(d):
    p=[x.strip() for x in d['q'].split('||')]
    return ' '.join(p) if len(p)<3 else p[0]+' '+' '.join(f'({"abcdefgh"[i]}) {x}' for i,x in enumerate(p[1:]))
def card(d,h='h1'):
    cond='<p class="cond">Case history in our wording. Every clinical detail and sub-question is included.</p>' if '||' in d['q'] else ''
    return f'<div class="qcard"><div class="qc-t"><p class="qc-n">Question {d["no"]} | {P["t"]}</p><{h} class="qc-h">{e(d["short"])}</{h}></div><div class="qc-m"><b>{d["marks"]}</b><span>marks</span></div></div><div class="qtext"><p class="ql">Question</p>{qhtml(d)}{cond}</div>'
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
<link rel="stylesheet" href="/menu.css">
<script src="/menu.js" defer></script>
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
os.makedirs(SITE+'/university',exist_ok=True)
css=open('university.css').read();open(SITE+'/university/university.css','w').write(css)
open(SITE+'/university/search.js','w').write(open('search.js').read())
SF='<form class="usf usm" action="/university/" role="search"><label class="vh" for="usm-q">Search university answers</label><input id="usm-q" name="q" type="search" placeholder="Search university answers" autocomplete="off"><button type="submit">Search</button></form>'
LOOP=open('paper.py').read()
for P in PAPERS:
    Q,PD,OFF=P['Q'],P['url'],P['off'];PDF=PD+P['pdf']
    TD=P['td'];exec(LOOP)
ALL=[d for p in PAPERS for d in p['Q']]
for p in PAPERS:
    for d in p['Q']:d['td']=p['td'];d['sub']=p['sub']
SUBS=list(dict.fromkeys(p['sub'] for p in PAPERS))
U='/university/'
ALIAS={'chronic-myeloid-leukaemia':'CML chronic myelogenous leukemia','chronic-complications-of-diabetes':'DM diabetic nephropathy retinopathy neuropathy','acute-decompensated-heart-failure':'ADHF AHF cardiac failure CCF pulmonary oedema','leptospirosis':'Weil disease','cardiac-biomarkers':'troponin CPK CK-MB BNP cardiac enzymes','oral-anticoagulants':'warfarin DOAC NOAC','acute-kidney-injury':'AKI acute renal failure ARF','sglt2-inhibitors':'gliflozin dapagliflozin empagliflozin','chronic-hepatitis-c-treatment':'HCV DAA','parkinsons-disease':'PD parkinsonism','parkinsons-disease-management':'PD parkinsonism levodopa','insulin-counselling':'diabetes DM counseling','organophosphorus-poisoning':'OP poisoning organophosphate OPC','metabolic-syndrome':'syndrome X insulin resistance','spontaneous-bacterial-peritonitis':'SBP ascites cirrhosis','type-2-lepra-reaction':'ENL erythema nodosum leprosum leprosy Hansen type 2','acute-respiratory-distress-syndrome':'ARDS','post-traumatic-stress-disorder':'PTSD posttraumatic','atopic-eczema':'atopic dermatitis','chronic-diarrhoea-in-hiv':'AIDS opportunistic infection'}
ALIAS.update({'squamous-cell-carcinoma-of-foot':'SCC epithelioma Marjolin ulcer skin cancer inguinal block dissection','tuberculous-cervical-lymphadenitis':'TB lymph node tubercular lymphadenopathy neck cold abscess collar stud','distributive-shock':'septic shock anaphylactic anaphylaxis neurogenic sepsis','consent-for-emergency-laparotomy':'','lipoma':'universal tumour tumor','surgical-dressings':'wound dressing VAC NPWT vacuum','undescended-testis':'cryptorchidism UDT orchidopexy ectopic testis','infantile-hypertrophic-pyloric-stenosis':'IHPS CHPS congenital hypertrophic pyloric stenosis Ramstedt','colonoscopy':'endoscopy','ludwigs-angina':'ludwig submandibular space infection','complications-of-parotid-surgery':'parotidectomy Frey syndrome facial nerve palsy','de-quervain-thyroiditis':'dequervains subacute thyroiditis granulomatous giant cell'})
assert set(ALIAS)<={d['slug'] for d in ALL}
def plain(h):
    h=re.sub(r'<(svg|figure)\b.*?</\1>',' ',h,flags=re.S);h=re.sub(r'</(p|li|td|th|h2|h3|tr)>','\n',h);h=html.unescape(re.sub('<[^>]+>','',h));return re.sub(r'\s*\n\s*','\n',h).strip()
idx=[dict(t=d['title'],a=ALIAS.get(d['slug'],''),u=d['td']+d['slug']+'/',p=p['t'],n=d['no'],m=d['marks'],q=qflat(d),h=' '.join(plain(x) for x in re.findall(r'<h[23].*?</h[23]>',d['body'],re.S)),b=plain(d['body'])+'\n'+'\n'.join(a+' '+v for a,v in d['viva'])) for p in PAPERS for d in p['Q']]
json.dump(idx,open(SITE+'/university/search.json','w'),ensure_ascii=False,separators=(',',':'))
def sect(s):
    P2=[p for p in PAPERS if p['sub']==s];D=sorted([d for d in ALL if d['sub']==s],key=lambda d:d['title'].lower())
    return f'<h2 class="sec az">{s}</h2><div class="modlist">'+''.join(f'<a class="modcard" href="{p["url"]}"><b>Paper {p["no"]}, March 2026</b><p>MBBS Third Professional Part II. 12 theory questions, 80 marks.</p><span class="n">Questions, answers and PDF</span></a>' for p in P2)+f'</div><h3 class="tph">{s} topics, A to Z</h3><ul class="tops">'+''.join(f'<li><a href="{d["td"]}{d["slug"]}/">{e(d["title"])}</a></li>' for d in D)+'</ul>'
m=f'''<section class="uhead"><div class="wrap"><h1>University question papers with answers</h1>
<p>MBBS theory papers of The Tamil Nadu Dr. M.G.R. Medical University. {len(ALL)} questions answered in full, with free PDFs.</p>
<form class="usf" id="us" action="/university/" role="search"><label class="vh" for="us-q">Search by disease, drug or question</label><input id="us-q" name="q" type="search" placeholder="Disease or drug" autocomplete="off"><button type="submit">Search</button></form>
<div class="utry"><span>Try:</span>{''.join(f'<button type="button" data-us="{x}">{x}</button>' for x in ['diabetes','shock','poisoning','thyroiditis'])}</div></div></section>
<div class="wrap uni ufront"><p class="us-s" id="us-s" role="status"></p><ul class="qs us-r" id="us-r"></ul>
<div id="us-b">{''.join(sect(s) for s in SUBS)}</div>
{after}</div><script src="/university/search.js" defer></script>'''
w(U,page(U,'MBBS University Question Papers with Answers, TN Dr. M.G.R. Medical University | QBace','MBBS university question papers of The Tamil Nadu Dr. M.G.R. Medical University with detailed model answers, diagrams and free PDF downloads.',m,{"@context":"https://schema.org","@type":"CollectionPage","name":"University question papers with answers","url":BASE+U}))

# sitemap + homepage
sm=open(SITE+'/sitemap.xml').read();sm=re.sub(r'  <url><loc>https://qbace.co.in/university/.*?</url>\n','',sm)
sm=sm.replace('</urlset>',''.join(f'  <url><loc>{BASE}{u}</loc><lastmod>2026-12-27</lastmod><priority>{p}</priority></url>\n' for u,p in [(U,'0.9')]+[(p['url'],'0.9') for p in PAPERS]+[(d['td']+d['slug']+'/','0.8') for d in ALL])+'</urlset>');open(SITE+'/sitemap.xml','w').write(sm)
ix=open(SITE+'/index.html').read()
if '/university/' not in ix:
    k='          <li><strong>PharmPro</strong>';assert ix.count(k)==1
    ix=ix.replace(k,'          <li><a href="/university/"><strong>University papers with answers</strong></a><span>MBBS theory questions of the TN Dr. M.G.R. Medical University, with detailed model answers and a free PDF.</span></li>\n'+k);open(SITE+'/index.html','w').write(ix)
print([(d['no'],d['words']) for d in ALL]);assert len({d['slug'] for d in ALL})==len(ALL)==12*len(PAPERS)
