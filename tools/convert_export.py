#!/usr/bin/env python3
"""Convert a QBace module export (xlsx/csv) into the generator's JSON.

The explanation column holds rich HTML written in the app's editor. That
HTML is not trusted and is never passed through as-is: it is parsed, and
only an allowed set of tags is rebuilt. Every attribute is dropped except
a vetted href.

The app colours its table rows to carry meaning - green for the correct
line, red for why an option fails, blue for neutral detail. Those inline
colours are translated into classes so the meaning survives while the
page keeps the site's own palette.

    python3 tools/convert_export.py <export.xlsx> --subject Surgery \
        --module "Breast: cancer management" --slug breast-cancer-management
"""
import sys, os, re, json, argparse, html
from html.parser import HTMLParser

ALLOWED = {"p","strong","em","b","i","u","ul","ol","li","br","sup","sub",
           "table","thead","tbody","tr","td","th","a","code","h4","span"}
DROP_WHOLE = {"script","style","iframe","object","embed","form","input","colgroup"}
SAFE_HREF = re.compile(r"^(https://|http://|/|#)")

GREEN = {"#d4ffd0", "#eaf7e8", "#2e6b3f", "#1c4428"}
RED   = {"#fdf1f1", "#a83a3a"}
BLUE  = {"#f2f6fc", "#1f5fa8", "#eef6fb", "#1f6e8c"}
AMBER = {"#fdf6e3", "#9a6b00"}
PLAIN = {"#2b3a4a", "#ffffff", "#c9d4e0"}   # ordinary text and borders: no class needed

def row_class(style):
    s = (style or "").lower()
    found = set(re.findall(r"#[0-9a-f]{6}", s)) - PLAIN
    if found & GREEN: return "ok"
    if found & RED:   return "no"
    if found & AMBER: return "warn"
    if found & BLUE:  return "info"
    return ""

class Clean(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.skip = 0
        self.figures = 0     # open figure blocks
        self.paras = 0       # open paragraphs
        self.dropped_links = []
        self.kept_links = 0

    def handle_starttag(self, tag, attrs):
        if tag in DROP_WHOLE:
            self.skip += 1
            return
        if self.skip:
            return
        if tag == "figure":
            self.figures += 1
            self.out.append('<div class="tbl">')
            return
        if tag == "table" and not self.figures:
            # some explanations hold bare tables: wrap them as a figure would
            self.out.append('<div class="tbl"><table>')
            return
        if tag == "p":
            self.paras += 1
        if tag not in ALLOWED:
            return
        a = dict(attrs)
        if tag == "a":
            href = (a.get("href") or "").strip()
            if SAFE_HREF.match(href):
                self.kept_links += 1
                off = href.startswith("http") and "qbace." not in href
                self.out.append('<a href="%s"%s>' % (
                    html.escape(href, quote=True),
                    ' target="_blank" rel="noopener"' if off else ""))
            else:
                self.dropped_links.append(href)
                self.out.append("<span>")
            return
        if tag == "span":
            cls = row_class(a.get("style", ""))
            self.out.append('<span class="t-%s">' % cls if cls else "<span>")
            return
        if tag in ("td", "th"):
            cls = row_class(a.get("style", ""))
            self.out.append("<%s%s>" % (tag, ' class="%s"' % cls if cls else ""))
            return
        self.out.append("<%s>" % tag)

    def handle_endtag(self, tag):
        if tag in DROP_WHOLE:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip:
            return
        if tag == "figure":
            self.figures = max(0, self.figures - 1)
            self.out.append("</div>")
            return
        if tag == "table" and not self.figures:
            self.out.append("</table></div>")
            return
        if tag == "p":
            if not self.paras:
                return       # a stray </p> would show as an empty line
            self.paras -= 1
        if tag not in ALLOWED:
            return
        if tag == "a":
            # closing tag matches whatever we opened; span or a both close safely
            self.out.append("</a>" if self.out and "<a href" in "".join(self.out[-6:]) else "</span>")
            return
        self.out.append("</%s>" % tag)

    def handle_data(self, data):
        if not self.skip:
            self.out.append(html.escape(data))

EMPTY_P = re.compile(r"<p>(?:\s|&nbsp;|\u00a0|<span[^>]*>|</span>|<br>)*</p>")

def clean_html(frag):
    c = Clean()
    c.feed(frag)
    c.close()
    out = EMPTY_P.sub("", "".join(c.out))
    return out, c.dropped_links, c.kept_links

SECTIONS = ("identify", "decide", "remember")

# A section heading is written three ways across exports: as <h3>IDENTIFY</h3>,
# as a one-cell table styled into a banner, or as a bold paragraph. All are
# matched by taking any h3, figure or p block whose entire visible text is
# just the section name.
BLOCK_RE = re.compile(r"<h3\b.*?</h3>|<figure\b.*?</figure>|<p\b.*?</p>", re.S | re.I)

def visible(frag):
    t = re.sub(r"<[^>]+>", " ", frag)
    t = t.replace("&nbsp;", " ").replace("\u00a0", " ")
    return " ".join(t.split())

def split_idr(expl):
    """Return the text before the first section, and the three sections."""
    body = expl
    m = re.search(r"<body[^>]*>(.*?)</body>", expl, re.S | re.I)
    if m:
        body = m.group(1)

    marks = []
    for mm in BLOCK_RE.finditer(body):
        name = visible(mm.group(0)).strip().lower().rstrip(":")
        if name in SECTIONS:
            marks.append((mm.start(), mm.end(), name))

    out, dropped, kept = {}, [], 0
    if not marks:
        return body, out, dropped, kept

    lead = body[: marks[0][0]]
    for i, (_, end, name) in enumerate(marks):
        stop = marks[i + 1][0] if i + 1 < len(marks) else len(body)
        frag, d, k = clean_html(body[end:stop])
        out[name] = frag
        dropped += d; kept += k
    return lead, out, dropped, kept

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--subject", required=True)
    ap.add_argument("--subject-slug")
    ap.add_argument("--module", required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--blurb", default="")
    ap.add_argument("--intro", default="")
    ap.add_argument("--explanations", help="directory of <question_id>.html files, "
                    "for exports whose explanation column holds a URL instead of the text")
    a = ap.parse_args()

    import pandas as pd
    df = (pd.read_csv(a.path, dtype=str) if a.path.lower().endswith((".csv", ".tsv"))
          else pd.read_excel(a.path, dtype=str)).fillna("")

    subj_slug = a.subject_slug or re.sub(r"[^a-z0-9]+", "-", a.subject.lower()).strip("-")
    src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "practice", "_src", subj_slug + ".json")

    data = {"subject": a.subject, "subject_slug": subj_slug,
            "intro": a.intro or "", "modules": []}
    if os.path.exists(src):
        data = json.load(open(src, encoding="utf-8"))
        if a.intro:
            data["intro"] = a.intro

    def explanation_for(r):
        v = (r.get("explanation") or "").strip()
        if not v.startswith("http"):
            return v
        if not a.explanations:
            raise SystemExit(
                "The explanation column holds URLs, not text. Fetch those files first "
                "and pass the directory with --explanations.")
        qid = (r.get("question_id") or "").strip()
        path = os.path.join(a.explanations, qid + ".html")
        if not os.path.exists(path):
            raise SystemExit("missing explanation file for %s: %s" % (qid, path))
        return open(path, encoding="utf-8", errors="replace").read()

    qs, all_dropped, all_kept, missing = [], [], 0, []
    for i, r in df.iterrows():
        lead, idr, dropped, kept = split_idr(explanation_for(r))
        all_dropped += dropped; all_kept += kept
        for need in ("identify", "decide", "remember"):
            if need not in idr:
                missing.append((i + 1, need))
        q = {"tag": "%s | %s" % (a.subject, a.module),
             "stem": r["question"].strip(),
             "options": [r["option_%d" % k].strip() for k in range(1, 5)],
             "answer": int(str(r["answer"]).strip()),
             "identify": idr.get("identify", ""),
             "decide": idr.get("decide", ""),
             "remember": idr.get("remember", ""),
             "html": True}
        if r.get("image_link", "").strip():
            q["image"] = r["image_link"].strip()
        wu = r.get("web_url", "").strip()
        if wu:
            if wu == q.get("image"):
                q["credit"] = {"name": r.get("web_name", "").strip() or "Source",
                               "url": wu}
            else:
                q["source"] = {"name": r.get("web_name", "").strip() or wu, "url": wu}
        if r.get("book_name", "").strip():
            q["book"] = {"name": r["book_name"].strip(),
                         "author": r.get("author_name", "").strip()}
        qs.append(q)

    data["modules"] = [m for m in data["modules"] if m["slug"] != a.slug]
    data["modules"].append({"title": a.module, "slug": a.slug,
                            "blurb": a.blurb, "questions": qs})
    data.pop("placeholder", None)

    os.makedirs(os.path.dirname(src), exist_ok=True)
    json.dump(data, open(src, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    print("wrote %s" % src)
    print("  %d questions, module '%s' under %s" % (len(qs), a.module, a.subject))
    print("  links kept: %d" % all_kept)
    if all_dropped:
        print("  links dropped (words kept): %s" % ", ".join(sorted(set(all_dropped))))
    if missing:
        print("  WARNING missing explanation sections: %s" % missing)
    imgs = [q["image"] for q in qs if "image" in q]
    if imgs:
        print("  images referenced: %d" % len(imgs))
        for u in imgs:
            print("      %s" % u)

if __name__ == "__main__":
    main()
