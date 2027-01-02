#!/usr/bin/env python3
"""Generate the blog from markdown files in blog/_src/.

One file per post. The front matter is a few key: value lines between
--- markers; everything after is markdown.

    ---
    title: What the free practice modules are for
    date: 2026-12-11
    description: One line that appears in search results and on the index.
    author: Dr Ilango Sethu
    ---

    Your text here.

Posts are written out as static HTML so search engines read them
without running anything.
"""
import os, re, glob, html, datetime
import markdown as md

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "blog", "_src")
OUT = os.path.join(ROOT, "blog")

def esc(s):
    return html.escape(s or "", quote=True)

def read_post(path):
    raw = open(path, encoding="utf-8").read()
    meta, body = {}, raw
    m = re.match(r"\s*---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = v.strip()
        body = m.group(2)

    slug = meta.get("slug") or os.path.splitext(os.path.basename(path))[0]
    for need in ("title", "date", "description"):
        if not meta.get(need):
            raise SystemExit("%s is missing '%s' in its front matter" % (path, need))
    try:
        when = datetime.date.fromisoformat(meta["date"])
    except ValueError:
        raise SystemExit("%s has a date that is not YYYY-MM-DD: %r" % (path, meta["date"]))

    rendered = md.markdown(body, extensions=["extra", "sane_lists", "smarty"])
    words = len(re.sub(r"<[^>]+>", " ", rendered).split())
    return {"slug": slug, "meta": meta, "date": when, "html": rendered,
            "words": words, "minutes": max(1, round(words / 220)),
            "draft": meta.get("draft", "").lower() in ("1", "true", "yes")}

def shell(title, desc, path, body, extra=""):
    return """<!doctype html>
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
<meta property="og:type" content="article">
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
  <a class="btn btn-blue" href="/#contact"><span class="hdr-full">Get the app</span><span class="hdr-short">Free trial</span><span class="hdr-days">5 days</span></a>
  <button class="menu-btn" type="button" aria-label="Menu" aria-expanded="false" aria-controls="site-nav"><svg class="bars" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg><svg class="x" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
</div></header>
<script>(function(){{var t=document.currentScript.previousElementSibling,b=t&&t.querySelector(".menu-btn");if(!b)return;function set(o){{t.classList.toggle("open",o);b.setAttribute("aria-expanded",o?"true":"false");b.setAttribute("aria-label",o?"Close menu":"Menu")}}b.addEventListener("click",function(){{set(!t.classList.contains("open"))}});t.querySelectorAll(".nav a").forEach(function(a){{a.addEventListener("click",function(){{set(false)}})}});document.addEventListener("keydown",function(e){{if(e.key==="Escape")set(false)}})}})();</script>
<main id="main">
{body}
</main>
<div class="cta-dock" id="trial-cta"><a class="float-cta" href="/#contact"><span class="lbl-full">Start your free trial</span><span class="lbl-short">Free trial</span><span class="days">5 days</span></a><button class="cta-x" type="button" aria-label="Hide the free trial button">&#215;</button></div>
<footer class="foot"><div class="wrap">
  <p><a href="/">QBace</a> prepares Indian medical students for MBBS exams, NEET PG and INI-CET.</p>
  <p><a href="/#contact">contactus@qbace.in</a> | <a href="/faq/">FAQ</a> | <a href="/privacy-policy/">Privacy policy</a></p>
</div></footer>
<script src="/site.js" defer></script>
</body>
</html>
""".format(title=esc(title), desc=esc(desc), path=path, body=body, extra=extra)

def nice_date(d):
    return "%d %s %d" % (d.day, d.strftime("%B"), d.year)

def build_post(p):
    path = "/blog/%s/" % p["slug"]
    m = p["meta"]
    author = m.get("author", "QBace")
    ld = ('<script type="application/ld+json">{"@context":"https://schema.org",'
          '"@type":"Article","headline":%s,"datePublished":"%s","author":{"@type":"Person","name":%s},'
          '"publisher":{"@type":"Organization","name":"QBace"},"mainEntityOfPage":"https://qbace.co.in%s"}</script>'
          % (__import__("json").dumps(m["title"]), p["date"].isoformat(),
             __import__("json").dumps(author), path))

    body = ['<article class="wrap page post">']
    body.append('<nav class="crumbs"><a href="/blog/">Blog</a><span class="sep">/</span><span>%s</span></nav>' % esc(m["title"]))
    if p["draft"]:
        body.append('<p class="draft">Draft. This post is not finished and should not be published.</p>')
    body.append("<h1>%s</h1>" % esc(m["title"]))
    body.append('<p class="byline">%s<span>%s</span><span>%d min read</span></p>'
                % (esc(author), nice_date(p["date"]), p["minutes"]))
    body.append('<div class="prose">%s</div>' % p["html"])
    body.append('<section class="after"><h2>Practise what you have just read.</h2>'
                '<p>Complete modules, free, with an explanation after every question.</p>'
                '<p><a class="btn btn-blue" href="/practice/">Open the free modules</a></p></section>')
    body.append("</article>")

    out = os.path.join(OUT, p["slug"], "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(
        shell("%s | QBace" % m["title"], m["description"], path, "\n".join(body), ld)
        .replace("https://qbace.co.in/og-image.png",
                 "https://qbace.co.in" + m.get("image", "/og-image.png")))
    print("  wrote /blog/%s/" % p["slug"])
    return path

def build_index(posts):
    body = ['<div class="wrap page">']
    body.append("<h1>The QBace blog</h1>")
    body.append('<p class="intent">Notes on how to prepare, written by the doctors who write the questions.</p>')
    if not posts:
        body.append('<p class="intent">No posts yet.</p>')
    body.append('<div class="postlist">')
    for p in posts:
        m = p["meta"]
        body.append('<a class="postcard" href="/blog/%s/">'
                    '<span class="pdate">%s</span>'
                    '<b>%s</b><p>%s</p>'
                    '<span class="pmeta">%s &middot; %d min read</span></a>'
                    % (p["slug"], nice_date(p["date"]), esc(m["title"]),
                       esc(m["description"]), esc(m.get("author", "QBace")), p["minutes"]))
    body.append("</div></div>")
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(
        shell("Blog | QBace",
              "Notes on preparing for NEET PG and INI-CET, written by the doctors who write the QBace questions.",
              "/blog/", "\n".join(body)))
    print("  wrote /blog/ (%d posts)" % len(posts))

def load_all(include_drafts=False):
    posts = [read_post(f) for f in sorted(glob.glob(os.path.join(SRC, "*.md")))]
    posts = [p for p in posts if include_drafts or not p["draft"]]
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts

def prune(keep):
    """Remove output for posts that no longer publish - a draft that was
    previewed locally would otherwise be left behind and go live."""
    import shutil
    for d in sorted(glob.glob(os.path.join(OUT, "*", ""))):
        name = os.path.basename(d.rstrip("/"))
        if name.startswith("_") or name in keep:
            continue
        shutil.rmtree(d)
        print("  removed /blog/%s/ (not a published post)" % name)

def main():
    posts = load_all()
    print("building %d post(s)" % len(posts))
    for p in posts:
        build_post(p)
    prune({p["slug"] for p in posts})
    build_index(posts)

if __name__ == "__main__":
    main()
