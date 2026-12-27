from playwright.sync_api import sync_playwright as P
import sys
B='/home/claude/qbace-site/university/'
A={'c1':('general-medicine',1),'c2':('general-medicine',2),'s1':('general-surgery',1)}
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);g=b.new_page()
    for k in (sys.argv[1:] or A):
     u,n=A[k]
     g.goto(f'file:///home/claude/uni/{k}.html');g.pdf(path=B+f'{u}/paper-{n}-march-2026/{u}-paper-{n}-march-2026-answers.pdf',format='A4',print_background=True,margin=dict(top='16mm',bottom='18mm',left='16mm',right='16mm'),display_header_footer=True,header_template='<span></span>',footer_template='<div style="font:8pt Arial;width:100%;padding:0 16mm;color:#475569;display:flex;justify-content:space-between"><span>QBace | qbace.co.in/university</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>',tagged=True,outline=True)
    b.close()
