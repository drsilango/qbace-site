for i,d in enumerate(Q):
    url=TD+d['slug']+'/'
    nav='<nav class="pn" aria-label="Questions">'+(f'<a href="{TD}{Q[i-1]["slug"]}/"><span>Previous</span>{e(Q[i-1]["title"])}</a>' if i else '<span></span>')+(f'<a class="nx" href="{TD}{Q[i+1]["slug"]}/"><span>Next</span>{e(Q[i+1]["title"])}</a>' if i<11 else '')+'</nav>'
    m=f'''<article class="wrap page uni">
{CR}<span class="sep">/</span><a href="{PD}">{P["t"]}</a><span class="sep">/</span><span>Question {d["no"]}</span></nav>
{SF}
{card(d)}
{outline(d)}
<div class="ans">{d["body"]}</div>
<div class="ans">{viva(d)}<h2>References</h2>{refs(d)}<p class="src">Examination: The Tamil Nadu Dr. M.G.R. Medical University, Third Professional MBBS Part II, March 2026, Q.P. Code {P["code"]}. The answer is written by QBace and is not an official answer key. For examination study only.</p></div>
{nav}
<p><a class="btn btn-line" href="{PD}">All questions in this paper</a></p>
{after}
</article>'''
    w(url,page(url,f'{d["title"]}: {d["marks"]}-mark university answer | QBace',d['desc'],m,ld(d['title'],url)))
def item(d):return f'<li><a href="{TD}{d["slug"]}/"><span class="mk">{d["marks"]} marks</span><b>{e(d["short"] if "||" in d["q"] else d["q"])}</b>'+(f'<span class="cs">{e(qflat(d))}</span>' if "||" in d["q"] else '')+'<span class="ol">'+e(', '.join(d['outline']))+'</span><span class="go">Read the answer</span></a></li>'
t=P['t']+': questions with answers'
meta=f'''<dl class="pmeta2"><div><dt>University</dt><dd>The Tamil Nadu Dr. M.G.R. Medical University</dd></div><div><dt>Examination</dt><dd>MBBS Third Professional Part II</dd></div><div><dt>Q.P. Code</dt><dd>{P["code"]}</dd></div><div><dt>Time and marks</dt><dd>Three hours, 100 marks (80 theory and 20 MCQs)</dd></div></dl>'''
m=f'''<article class="wrap page uni">
{CR}<span class="sep">/</span><span>{P["t"]}</span></nav>
{SF}
<h1>{t}</h1>
<p class="intent">All 12 theory questions, each with a complete model answer, diagram, viva questions and references.</p>
{meta}
<p class="dl"><a class="btn btn-blue" href="{PDF}" download>Download all answers (PDF)</a> <a class="btn btn-line" href="{OFF}" rel="noopener">Official question paper</a></p>
{''.join(f'<h2 class="sec">{n} <span>{mk}</span></h2><ol class="qs" >'+''.join(item(d) for d in Q[x:y])+'</ol>' for n,mk,x,y in P["secs"])}
<p class="src">The official PDF contains several sessions; the March 2026 paper is on {P["pg"]}. The answers are written by QBace and are not an official answer key. The 20 MCQs are not included here.</p>
{after}
</article>'''
w(PD,page(PD,f'TN Dr. M.G.R. Medical University General Medicine Paper {P["no"]} March 2026: Questions with Answers | QBace',f'MBBS Third Professional Part II, {P["t"]} (Q.P. Code {P["code"]}): all 12 theory questions with detailed model answers, diagrams and a free PDF.',m,ld(t,PD)))
# print
pr=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{P["t"]}: answers</title><style>:root{{--ink:#14213D;--ink-soft:#4A5872;--line:#D9E1EE;--white:#fff;--paper:#F6F8FC;--blue:#0052CC;--sans:Arial,sans-serif;--serif:Arial,sans-serif}}*{{box-sizing:border-box}}body{{font:11.5pt/1.45 Arial,sans-serif;color:#14213D;margin:0}}{css}
.uni .qcard,.uni .utbl th{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}*{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}.q1{{break-before:page}}.ans p,.ans li,.utbl td,.utbl th{{font-size:11pt!important;line-height:1.42!important}}.ans h2{{font-size:14pt!important;break-after:avoid;margin:16pt 0 6pt!important}}.ans h3{{font-size:12pt!important;break-after:avoid}}.utbl tr,.fig,.qcard,.viva dt{{break-inside:avoid}}.viva dt{{break-after:avoid}}.fig svg{{max-height:270px}}.ans p:has(>strong:only-child){{break-after:avoid}}.ans li{{break-inside:avoid}}.cover h1{{font-size:26pt;line-height:1.15;margin:30pt 0 10pt}}.cover ol{{padding-left:22pt}}.cover h2{{break-after:avoid}}.cover li{{margin:5pt 0}}a{{color:inherit}}</style></head><body class="uni"><section class="cover"><p style="font-weight:700;color:#006AFF;font-size:16pt">QBace</p><h1>{t}</h1><p>The Tamil Nadu Dr. M.G.R. Medical University. MBBS Third Professional Part II. Q.P. Code {P["code"]}. Three hours, 100 marks (80 theory and 20 MCQs).</p>{''.join(f'<h2>{n} ({mk})</h2><ol>'+''.join(f'<li>{qhtml(d)}</li>' for d in Q[x:y])+'</ol>' for n,mk,x,y in P["secs"])}<p class="src">Questions: The Tamil Nadu Dr. M.G.R. Medical University. Case histories are in our wording, with every clinical detail and sub-question included. The answers are written by QBace and are not an official answer key. For examination study only. More papers: qbace.co.in/university</p></section>{''.join(f'<section class="q1">{card(d,"h1")}<div class="ans">{d["body"]}{viva(d)}<h2>References</h2>{refs(d)}</div></section>' for d in Q)}</body></html>'''
open(P['dir']+'.html','w').write(pr)
