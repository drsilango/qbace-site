#!/usr/bin/env python3
"""Generate the free practice pages from JSON in practice/_src/.

Questions are written into the HTML, not fetched by script, so search
engines index every stem. The JS only handles answering.
"""
import json, os, re, html, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "practice", "_src")
OUT = os.path.join(ROOT, "practice")

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://qbace.co.in{path}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://qbace.co.in{path}">
<meta property="og:image" content="https://qbace.co.in/og-image.png">
<meta property="og:type" content="website">
<link rel="icon" href="/logo.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=Schibsted+Grotesk:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/site.css">
{extra}
<script src="/meta-pixel.js" async></script>
<link rel="stylesheet" href="/menu.css">
<script src="/menu.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
  <a class="logo" href="/"><img class="logo-mark" src="/logo.png" alt="" width="38" height="38">QBace</a>
  <nav class="nav" id="site-nav" aria-label="Main">
    <div class="dd">
      <button class="dd-btn" type="button" aria-expanded="false" aria-controls="dd-panel">What is in QBace?<svg viewBox="0 0 12 12" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 4l4 4 4-4"/></svg></button>
      <div class="dd-panel" id="dd-panel">
        <a href="/bootcamps/">Bootcamps<small>Topic-by-topic modules of about 20 questions</small></a>
        <a href="/#drills">Drills<small>Short timed sets from previous year concepts</small></a>
        <a class="nav-pq" href="/prof-q/">Prof Q<small>The AI tutor that answers from textbooks</small></a>
        <a href="/university/">University<small>MBBS theory papers with model answers</small></a>
        <a href="/practice/">Free practice<small>Full modules on this site, no sign-in</small></a>
      </div>
    </div>
    <a href="/how-we-planned-your-success/">PYQ coverage</a>
    <a href="/notes/">Notes</a>
    <a href="/tools/">Tools</a>
    <a href="/blog/">Blog</a>
    <a href="/#plans">Plans</a>
    <a href="/#contact">Contact</a>
  </nav>
  <a class="btn btn-blue" href="#get"><span class="hdr-full">Get the app</span><span class="hdr-short">Free trial</span><span class="hdr-days">5 days</span></a>
  <button class="menu-btn" type="button" aria-label="Menu" aria-expanded="false" aria-controls="site-nav"><svg class="bars" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg><svg class="x" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
</div></header>
<script>(function(){{var t=document.currentScript.previousElementSibling,b=t&&t.querySelector(".menu-btn");if(!b)return;function set(o){{t.classList.toggle("open",o);b.setAttribute("aria-expanded",o?"true":"false");b.setAttribute("aria-label",o?"Close menu":"Menu")}}b.addEventListener("click",function(){{set(!t.classList.contains("open"))}});t.querySelectorAll(".nav a").forEach(function(a){{a.addEventListener("click",function(){{set(false)}})}});document.addEventListener("keydown",function(e){{if(e.key==="Escape")set(false)}})}})();</script>
<main id="main">
"""

FOOT = """<section class="getapp" id="get"><div class="wrap">
  <h2>Keep going in the QBace app.</h2>
  <p>Bootcamps, timed drills, Megabattles and Prof Q across 17 subjects. Start with a free 5-day trial.</p>
  <div class="ga-stores">
    <a class="btn ga-store" href="https://play.google.com/store/apps/details?id=com.prod.qbace&amp;hl=en_IN" target="_blank" rel="noopener"><small>Get it on</small><span>Google Play</span></a>
    <a class="btn ga-store" href="https://apps.apple.com/app/qbace/id6739420036" target="_blank" rel="noopener"><small>Download on the</small><span>App Store</span></a>
  </div>
</div></section>
</main>
<div class="cta-dock" id="trial-cta"><a class="float-cta" href="#get"><span class="lbl-full">Start your free trial</span><span class="lbl-short">Free trial</span><span class="days">5 days</span></a><button class="cta-x" type="button" aria-label="Hide the free trial button">&#215;</button></div>
<footer class="foot"><div class="wrap">
  <p><a href="/">QBace</a> prepares Indian medical students for MBBS exams, NEET PG and INI-CET.</p>
  <p><a href="/#contact">contactus@qbace.in</a> | <a href="/faq/">FAQ</a> | <a href="/privacy-policy/">Privacy policy</a></p>
</div></footer>
<script src="/site.js" defer></script>
</body>
</html>
"""

def esc(s):
    return html.escape(s, quote=True)

def stem_html(stem):
    """<<text>> marks a decisive clue, highlighted once the student answers."""
    parts = re.split(r"<<(.+?)>>", stem)
    out = []
    for i, p in enumerate(parts):
        out.append('<span class="clue">%s</span>' % esc(p) if i % 2 else esc(p))
    return "".join(out)

# Links inside explanations, as markdown [text](url) or a plain <a href>.
LINK_RE = re.compile(
    r"\[([^\]]+)\]\(([^)\s]+)\)"            # [label](href)
    r"|<a\s[^>]*href=[\"']([^\"']+)[\"'][^>]*>(.*?)</a>",  # <a href="...">label</a>
    re.I | re.S)

# Only these destinations are turned into working links. Everything else
# keeps its words and loses the link: an export is data, not trusted markup,
# so no href goes through without being checked first.
SAFE_HREF = re.compile(r"^(https://|http://|/|#)")

LINK_REPORT = {"kept": 0, "dropped": []}

def one_link(href, label):
    href = (href or "").strip()
    label = (label or "").strip()
    if SAFE_HREF.match(href):
        LINK_REPORT["kept"] += 1
        offsite = href.startswith("http") and "qbace." not in href
        extra = ' target="_blank" rel="noopener"' if offsite else ""
        return '<a href="%s"%s>%s</a>' % (esc(href), extra, esc(label))
    # app deep links and anything unrecognised: keep the words, drop the link
    LINK_REPORT["dropped"].append(href)
    return esc(label)

def rich(text):
    """Escape everything, then rebuild only the links we have vetted."""
    out_paras = []
    for chunk in [c.strip() for c in re.split(r"\n\s*\n", text.strip()) if c.strip()]:
        bits, pos = [], 0
        for m in LINK_RE.finditer(chunk):
            bits.append(esc(chunk[pos:m.start()]))
            if m.group(1) is not None:
                bits.append(one_link(m.group(2), m.group(1)))
            else:
                bits.append(one_link(m.group(3), m.group(4)))
            pos = m.end()
        bits.append(esc(chunk[pos:]))
        out_paras.append("<p>%s</p>" % "".join(bits))
    return "".join(out_paras)

def paras(text):
    return rich(text)

def non_ascii(text):
    return sorted({c for c in text if ord(c) > 127})

def crumbs(items):
    bits = []
    for i, (label, href) in enumerate(items):
        bits.append('<a href="%s">%s</a>' % (href, esc(label)) if href else "<span>%s</span>" % esc(label))
    return '<nav class="crumbs">%s</nav>' % '<span class="sep">/</span>'.join(bits)

def write(path, body):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(body)
    print("  wrote", path.replace(ROOT, "") or path)

def build_module(subj, mod):
    qs = mod["questions"]
    path = "/practice/%s/%s/" % (subj["subject_slug"], mod["slug"])
    title = "%s MCQs: %s | Free NEET PG practice | QBace" % (subj["subject"], mod["title"])
    desc = "%d free NEET PG and INI-CET questions on %s, each with an explanation that names the decisive clue." % (len(qs), mod["title"].lower())

    # Quiz schema so the page is eligible for rich results
    ld = {"@context": "https://schema.org", "@type": "Quiz",
          "name": "%s: %s" % (subj["subject"], mod["title"]),
          "about": {"@type": "Thing", "name": subj["subject"]},
          "educationalLevel": "Postgraduate medical entrance",
          "numberOfQuestions": len(qs)}
    extra = '<script type="application/ld+json">%s</script>' % json.dumps(ld)

    b = [HEAD.format(title=esc(title), desc=esc(desc), path=path, extra=extra)]
    b.append('<div class="wrap page">')
    b.append(crumbs([("Free practice", "/practice/"), (subj["subject"], "/practice/%s/" % subj["subject_slug"]), (mod["title"], None)]))
    if subj.get("placeholder"):
        b.append('<p class="draft">Placeholder content. These questions are stand-ins for the module export and must be replaced before publication.</p>')
    b.append("<h1>%s</h1>" % esc(mod["title"]))
    b.append('<p class="lede">%s</p>' % esc(mod.get("blurb", "")))
    b.append('<p class="meta"><strong>%d questions</strong><span>Free, no sign-in</span><span>Answer, then read why</span></p>' % len(qs))

    b.append('<ol class="qlist" start="1">')
    for i, q in enumerate(qs, 1):
        b.append('<li class="q" data-answer="%d">' % q["answer"])
        b.append('<div class="q-head"><strong>Question %d</strong><span>%s</span></div>' % (i, esc(q.get("tag", subj["subject"]))))
        b.append('<p class="stem">%s</p>' % stem_html(q["stem"]))
        if q.get("image"):
            cr = q.get("credit") or {}
            cap = ""
            if cr.get("name"):
                who = esc(cr["name"])
                if cr.get("url"):
                    who = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(cr["url"]), who)
                cap = "<figcaption>Image: %s</figcaption>" % who
            b.append('<figure class="qimg"><img src="%s" alt="%s" loading="lazy">%s</figure>'
                     % (esc(q["image"]), esc(q.get("alt") or "Clinical image for question %d" % i), cap))
        b.append('<ul class="opts" role="list">')
        for j, opt in enumerate(q["options"], 1):
            b.append('<li><button class="opt" type="button" data-k="%d"><span class="k">%s</span>%s</button></li>'
                     % (j, "ABCD"[j - 1], esc(opt)))
        b.append("</ul>")
        body = (lambda t: t) if q.get("html") else paras
        b.append('<div class="idr"><p class="verdict"></p>'
                 '<div class="step"><h3>Identify</h3>%s</div>'
                 '<div class="step"><h3>Decide</h3>%s</div>'
                 '<div class="step keep"><h3>Remember</h3>%s</div>'
                 '</div>'
                 % (body(q["identify"]), body(q["decide"]), body(q["remember"])))
        src = q.get("source")
        bk = q.get("book")
        if src or bk:
            bits = []
            if src:
                bits.append('<a href="%s" target="_blank" rel="noopener">%s</a>'
                            % (esc(src["url"]), esc(src["name"])))
            if bk:
                bits.append(esc(bk["name"] + (", " + bk["author"] if bk.get("author") else "")))
            b.append('<p class="src">Source: %s</p>' % " | ".join(bits))
        b.append("</li>")
    b.append("</ol>")

    b.append('<section class="after"><h2>That is one module of %d.</h2>'
             '<p>The app holds the rest of %s, with timed drills and full-length Megabattles on top.</p>'
             '<p><a class="btn btn-blue" href="/#download">Get the app</a> '
             '<a class="btn btn-line" href="/practice/%s/">More %s modules</a></p></section>'
             % (len(qs), esc(subj["subject"].lower()), subj["subject_slug"], esc(subj["subject"].lower())))
    b.append("</div>")
    b.append(FOOT)
    write(os.path.join(OUT, subj["subject_slug"], mod["slug"], "index.html"), "\n".join(b))
    return path

def build_subject(subj):
    live = [m for m in subj["modules"] if m["questions"]]
    path = "/practice/%s/" % subj["subject_slug"]
    title = "Free %s MCQs for NEET PG and INI-CET | QBace" % subj["subject"]
    desc = subj["intro"][:300]

    b = [HEAD.format(title=esc(title), desc=esc(desc), path=path, extra="")]
    b.append('<div class="wrap page">')
    b.append(crumbs([("Free practice", "/practice/"), (subj["subject"], None)]))
    b.append("<h1>%s</h1>" % esc(subj["subject"]))
    # the opening states how to work this subject - intent, not a heading
    b.append('<p class="intent">%s</p>' % esc(subj["intro"]))
    b.append('<div class="modlist">')
    for m in subj["modules"]:
        n = len(m["questions"])
        if n:
            b.append('<a class="modcard" href="/practice/%s/%s/">'
                     '<b>%s</b><p>%s</p><span class="n">%d questions, free</span></a>'
                     % (subj["subject_slug"], m["slug"], esc(m["title"]), esc(m.get("blurb", "")), n))
        else:
            b.append('<div class="modcard soon"><b>%s</b><p>%s</p><span class="n">Coming shortly</span></div>'
                     % (esc(m["title"]), esc(m.get("blurb", ""))))
    b.append("</div>")
    b.append("</div>")
    b.append(FOOT)
    write(os.path.join(OUT, subj["subject_slug"], "index.html"), "\n".join(b))
    return len(live)

def build_index(subjects):
    title = "Free NEET PG and INI-CET practice questions by subject | QBace"
    desc = "Complete practice modules, free and without sign-in, with an explanation after every question that names the decisive clue."
    b = [HEAD.format(title=esc(title), desc=esc(desc), path="/practice/", extra="")]
    b.append('<div class="wrap page">')
    b.append("<h1>Practise free, by subject.</h1>")
    b.append('<p class="intent">Complete modules, not samplers. Answer a question and the explanation names the clue that decided it, '
             'the trap that was set for you, and the one line worth carrying into the exam hall. No sign-in, nothing to install.</p>')
    b.append('<div class="subgrid">')
    for s in subjects:
        n = sum(len(m["questions"]) for m in s["modules"])
        mods = len([m for m in s["modules"] if m["questions"]])
        b.append('<a class="subcard" href="/practice/%s/"><b>%s</b><span>%d questions in %d module%s</span></a>'
                 % (s["subject_slug"], esc(s["subject"]), n, mods, "" if mods == 1 else "s"))
    b.append("</div></div>")
    b.append(FOOT)
    write(os.path.join(OUT, "index.html"), "\n".join(b))

# pages outside the practice section, kept here so one build writes one sitemap
STATIC = [("/", "1.0"), ("/prof-q/", "0.9"), ("/bootcamps/", "0.9"), ("/notes/", "0.9"), ("/notes/iron-deficiency-anaemia/", "0.8"),
          ("/notes/megaloblastic-anaemia/", "0.8"), ("/tools/", "0.9"), ("/microbiology/", "0.9"), ("/microbiology/bacteriology/", "0.8"),
          ("/microbiology/gram-positive-cocci/", "0.8"), ("/microbiology/gram-positive-bacilli/", "0.8"),
          ("/microbiology/gram-negative-bacilli/", "0.8"), ("/biochemistry/", "0.9"),
          ("/biochemistry/citric-acid-cycle/", "0.8"), ("/how-we-planned-your-success/", "0.8")]

def build_sitemap(subjects):
    import datetime
    today = datetime.date.today().isoformat()
    urls = list(STATIC) + [("/practice/", "0.9")]
    try:
        import build_blog
        posts = build_blog.load_all()
        if posts:
            urls.append(("/blog/", "0.9"))
            urls += [("/blog/%s/" % p["slug"], "0.7") for p in posts]
    except Exception as e:
        print("  (blog not included in the sitemap: %s)" % e)
    for s in subjects:
        urls.append(("/practice/%s/" % s["subject_slug"], "0.8"))
        for m in s["modules"]:
            if m["questions"]:
                urls.append(("/practice/%s/%s/" % (s["subject_slug"], m["slug"]), "0.7"))
    # Other sections (university, faq, ...) are in the sitemap but not known here,
    # so existing entries are always kept and only missing pages are added.
    out = os.path.join(ROOT, "sitemap.xml")
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n</urlset>\n')
    if os.path.exists(out):
        xml = open(out, encoding="utf-8").read()
    new = ['  <url><loc>https://qbace.co.in%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>\n'
           % (path, today, pri) for path, pri in urls
           if "<loc>https://qbace.co.in%s</loc>" % path not in xml]
    xml = xml.replace("</urlset>", "".join(new) + "</urlset>")
    with open(out, "w", encoding="utf-8") as f:
        f.write(xml)
    print("  sitemap.xml: %d page(s) added" % len(new))

def main():
    files = sorted(glob.glob(os.path.join(SRC, "*.json")))
    subjects = [json.load(open(f, encoding="utf-8")) for f in files]
    print("building %d subject(s)" % len(subjects))
    for s in subjects:
        build_subject(s)
        for m in s["modules"]:
            if m["questions"]:
                build_module(s, m)
    build_index(subjects)
    build_sitemap(subjects)
    total = sum(len(m["questions"]) for s in subjects for m in s["modules"])
    odd = set()
    for sub in subjects:
        for m in sub["modules"]:
            for q in m["questions"]:
                for field in ("stem", "identify", "decide", "remember"):
                    odd.update(non_ascii(q[field]))
                for o in q["options"]:
                    odd.update(non_ascii(o))
    if LINK_REPORT["kept"]:
        print("links kept: %d" % LINK_REPORT["kept"])
    if LINK_REPORT["dropped"]:
        from collections import Counter
        print("LINKS DROPPED (words kept, link removed) - these need a web address:")
        for href, n in Counter(LINK_REPORT["dropped"]).most_common():
            print("    %4dx  %s" % (n, href if href else "(empty href)"))
    if odd:
        print("NOTE: characters outside plain ASCII in the content: %s"
              % " ".join("%s (U+%04X)" % (c, ord(c)) for c in sorted(odd)))
        print("      house style is ASCII only - review before publishing")
    print("done: %d questions across %d subject(s)" % (total, len(subjects)))

if __name__ == "__main__":
    main()
