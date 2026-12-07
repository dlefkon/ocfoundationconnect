#!/usr/bin/env python3
"""Build the DRAFT-*.md shelf into live pages for ocfoundationconnect.com.

David's go given Dec 7, 2026. Uses build_site.py components (render,
short_form, disclosure, seo_inject, write_sitemap_robots) so draft pages
inherit the exact live chrome, disclosure, forms and SEO layer.
Writes a JSON report of what was built/skipped and why.
"""
import os, re, sys, json, html as H
import importlib.util

BASE = os.path.expanduser(
    "~/workspace/goals/become-a-billionaire/files/ocfoundationconnect-site")
spec = importlib.util.spec_from_file_location(
    "build_site", os.path.join(BASE, "build_site.py"))
bs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bs)  # rebuilds core pages + sitemap with core URLs

BIZ_PLAIN = bs.BIZ_PLAIN
SKIP_FILES = {"DRAFT-faq-additions.md", "DRAFT-thank-you-flow.md"}
HOLD_FILES = {  # drafts whose own header flags them for David's wording OK
    "DRAFT-es-privacidad.md": "legal text — draft itself flags: David should approve wording before deploy",
    "DRAFT-es-terminos.md": "legal text — draft itself flags: David should approve wording before deploy",
}
LEGAL_SLUGS = {"politica-de-privacidad", "terminos", "accesibilidad"}
FALLBACK_SLUGS = {  # drafts with no Proposed URL line — slug the draft itself links to
    "DRAFT-basement-utility-sink-leak-guide.md": "/basement-utility-sink-leak-or-groundwater/",
    "DRAFT-drain-tile-clog-guide.md": "/clogged-drain-tile/",
    "DRAFT-iron-bacteria-guide.md": "/iron-bacteria-orange-slime/",
    "DRAFT-sump-float-switch-guide.md": "/sump-pump-float-switch/",
}

META_MARKERS = (
    "draft only", "not deployed", "proposed url", "deploy on david",
    "internal links", "buyer coverage", "faithful translation",
    "flagged for david", "legal text", "source: live", "twin of the live",
    "david's word", "david’s word", "status: draft",
    "is a referral service, not a contractor",
    "es un servicio de referidos, no un contratista",
    ".md", "twin backlog", "both deploy", "sibling guides",
    "this draft", "guide draft", "draft itself", "follow-up draft",
    "from the same run", "cross-link once deployed",
    "prior drafts", "draft pattern", "monitoring draft", "sump draft",
    "(draft)", "face of the draft",
)


def scrub(text):
    """Remove editorial/meta sentences that some drafts embed mid-paragraph
    (status lines, source notes, internal-link lists, duplicate disclosure)."""
    t = re.sub(r"\[[^\]]*(internal links|draft|proposed)[^\]]*\]", "", text,
               flags=re.I)
    parts = re.split(r"(?<=[.!?])\s+", t)
    kept = [p for p in parts
            if not any(m in p.lower() for m in META_MARKERS)]
    return " ".join(kept).strip()

DROP_PREFIXES = (
    "# draft", "draft only", "drafted", "proposed url", "status:", "note:",
    "en source:", "internal links", "es twins still", "buyer coverage note",
    "spanish twin", "deploy on", "**title:**", "**h1:**", "**intro:**",
    "**cta:**", "cta:", "cta →", "**qué sigue:**", "**que sigue:**",
    "**please read:**", "**aviso", "new diagnostic guide", "new guide",
    "page type:", "type:", "audience:", "spanish twin to follow",
    "es twin:", "translation of", "source page:", "sibling guides",
)
DROP_SECTIONS = ("disclosure + cta", "disclosure", "cta", "fuentes", "sources")


def clean_url(raw):
    m = re.search(r"(/[a-z0-9\-/]+/)", raw)
    return m.group(1) if m else None


def inline(text):
    text = scrub(text)
    t = H.escape(text, quote=False)
    t = re.sub(r"\[([^\]]+)\]\((/[^)\s]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\"=(\w])/((?:es/)?[a-z0-9][a-z0-9\-]*(?:/[a-z0-9\-]+)*/)",
               r'<a href="/\1">/\1</a>', t)
    t = t.replace('<a href="/es/">/es/</a>',
                  '<a href="/es/impermeabilizacion-de-sotanos/">'
                  '/es/impermeabilizacion-de-sotanos/</a>')
    return t


def clean_heading(h):
    """Strip draft-header dressing from a '# ' heading: leading 'DRAFT —',
    twin/town descriptors, and trailing '(NOT deployed …)' parentheticals."""
    h = re.sub(r"^DRAFT\s*[—-]\s*", "", h)
    h = re.sub(r"^(Spanish twin|ES twin|Town page|Town Page):\s*", "", h)
    h = re.sub(r"\s*\([^)]*(deployed|David)[^)]*\)\s*$", "", h, flags=re.I)
    return h.strip()


def plain(text):
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return re.sub(r"\*\*?", "", t).strip()


def problem_for(slug, lang):
    s = slug.lower()
    if "crawl" in s or "espacio-de-arrastre" in s or "encapsulacion" in s:
        return "crawl"
    if "sump" in s or "ejector" in s or "sumidero" in s:
        return "sump"
    if "bowing" in s or "arquead" in s or "wall-anchor" in s or "tieback" in s:
        return "bowing"
    if "mold" in s or "moho" in s or "olor" in s or "smell" in s or "humidity" in s:
        return "mold"
    if "settling" in s or "asentamiento" in s or "heaving" in s or "settlement" in s:
        return "floors"
    if "crack" in s or "grieta" in s or "parging" in s:
        return "cracks"
    if ("water" in s or "leak" in s or "drain" in s or "rain" in s or "lluvia" in s
            or "agua" in s or "sewer" in s or "septic" in s or "gutter" in s
            or "downspout" in s or "grading" in s or "sotano" in s or "sótano" in s):
        return "water"
    return ""


def convert(fname):
    path = os.path.join(BASE, fname)
    text = open(path, encoding="utf-8").read()
    lines = text.splitlines()
    lang = "es" if fname.startswith("DRAFT-es-") else "en"

    url = None
    for ln in lines[:12]:
        if "proposed url" in ln.lower():
            after = ln[ln.lower().index("proposed url"):]
            url = clean_url(after)
            break
    if not url:
        url = FALLBACK_SLUGS.get(fname)
    if not url:
        return {"file": fname, "status": "skipped", "reason": "no Proposed URL"}

    title = h1 = intro = None
    for ln in lines:
        s = ln.strip()
        if title is None and s.lower().startswith("**title:**"):
            title = plain(s.split(":", 1)[1] if ":" in s[9:] else s[9:])
            title = re.sub(r"^\*\*Title:\*\*\s*", "", s)
            title = plain(title)
        if h1 is None and s.lower().startswith("**h1:**"):
            h1 = plain(re.sub(r"^\*\*H1:\*\*\s*", "", s))
        if intro is None and s.lower().startswith("**intro:**"):
            intro = plain(re.sub(r"^\*\*Intro:\*\*\s*", "", s))

    # body conversion
    sections = []
    cur = []
    listbuf = []
    listtag = None
    drop_section = False
    h1_candidates = []
    first_para = None

    def flush_list():
        nonlocal listbuf, listtag
        if listbuf:
            items = "\n".join(f"    <li>{inline(i)}</li>" for i in listbuf)
            cur.append(f"  <{listtag}>\n{items}\n  </{listtag}>")
            listbuf, listtag = [], None

    def flush_section():
        nonlocal cur
        flush_list()
        if cur:
            sections.append("<section>\n" + "\n".join(cur) + "\n</section>")
            cur = []

    for ln in lines:
        s = ln.strip()
        low = s.lower()
        if not s:
            flush_list()
            continue
        if s.startswith("## "):
            flush_section()
            heading = plain(s[3:])
            heading = re.sub(r"\s*\((?:draft|not deployed)[^)]*\)", "", heading,
                             flags=re.I)
            drop_section = heading.lower() in DROP_SECTIONS
            if not drop_section:
                cur.append(f"  <h2>{H.escape(heading)}</h2>")
            continue
        if drop_section:
            continue
        if s.startswith("# "):
            h1_candidates.append(plain(s[2:]))
            continue
        if s == "---":
            continue
        if any(low.startswith(p) for p in DROP_PREFIXES):
            continue
        if low.startswith("**title:**") or low.startswith("**h1:**") or low.startswith("**intro:**"):
            continue
        m = re.match(r"^[-*]\s+(.*)", s)
        if m:
            if re.match(r"(?i)draft\b", m.group(1)):
                continue  # cross-reference to an unpublished draft — not copy
            if listtag not in (None, "ul"):
                flush_list()
            listtag = "ul"
            listbuf.append(m.group(1))
            continue
        m = re.match(r"^\d+[.)]\s+(.*)", s)
        if m:
            if listtag not in (None, "ol"):
                flush_list()
            listtag = "ol"
            listbuf.append(m.group(1))
            continue
        flush_list()
        rendered = inline(s)
        if not rendered:
            continue
        if first_para is None and not s.startswith("**"):
            fp = plain(scrub(s))
            if fp:
                first_para = fp
        cur.append(f"  <p>{rendered}</p>")
    flush_section()

    if h1 is None and h1_candidates:
        non_draft = [c for c in h1_candidates if not c.upper().startswith("DRAFT")]
        h1 = clean_heading(non_draft[0] if non_draft else h1_candidates[0])
    if h1 is None and title:
        h1 = title.split("|")[0].strip()
    if not h1:
        return {"file": fname, "status": "skipped", "reason": "no H1/title found"}
    if title is None:
        title = h1 + " | " + BIZ_PLAIN
    lede = scrub(intro) if intro else (first_para or "")
    body_text_len = len(plain(" ".join(sections)))
    if body_text_len < 200:
        return {"file": fname, "status": "skipped",
                "reason": f"body too thin ({body_text_len} chars)"}

    desc_src = lede if len(lede) >= 60 else (first_para or lede)
    desc = desc_src if len(desc_src) <= 158 else desc_src[:155].rsplit(" ", 1)[0] + "…"
    desc = desc.replace('"', "'")

    slug = url.strip("/")
    is_legal = lang == "es" and slug.split("/")[-1] in LEGAL_SLUGS
    body = bs.disclosure(lang) + "\n" + "\n".join(sections)
    if not is_legal:
        if lang == "es":
            form_head = "Pida una cotización gratuita"
            toggle = "/"
        else:
            form_head = "Get a free estimate for your home"
            toggle = "/es/impermeabilizacion-de-sotanos/"
        fid = "sf-" + slug.replace("/", "-")[-14:]
        body += (f"\n<section>\n  <h2>{form_head}</h2>\n"
                 f"  {bs.short_form(lang, problem_for(slug, lang), fid)}\n</section>")
    else:
        toggle = "/"
    if lang == "es" and not is_legal:
        toggle = "/"
    html = bs.render(lang, H.escape(title, quote=True), desc, toggle, body,
                     hero_h1=H.escape(h1), hero_lede=H.escape(lede))
    html = bs.seo_inject(html, url)
    rel = slug + "/index.html"
    dest = os.path.join(BASE, rel)
    if os.path.exists(dest):
        return {"file": fname, "status": "skipped", "reason": f"URL collision: {url} already built"}
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(html)
    return {"file": fname, "status": "built", "url": url, "title": title,
            "body_chars": body_text_len}


def main():
    results = []
    for fname in sorted(os.listdir(BASE)):
        if not fname.startswith("DRAFT-") or not fname.endswith(".md"):
            continue
        if fname in SKIP_FILES:
            results.append({"file": fname, "status": "skipped",
                            "reason": "not a standalone page (flow/FAQ-additions doc)"})
            continue
        if fname in HOLD_FILES:
            results.append({"file": fname, "status": "held",
                            "reason": HOLD_FILES[fname]})
            continue
        try:
            results.append(convert(fname))
        except Exception as e:  # keep going; report the failure
            results.append({"file": fname, "status": "error", "reason": repr(e)})
    urls = bs.write_sitemap_robots(BASE)
    built = [r for r in results if r["status"] == "built"]
    print(f"BUILT: {len(built)}  SKIPPED/ERR: {len(results) - len(built)}  SITEMAP URLS: {len(urls)}")
    for r in results:
        if r["status"] != "built":
            print(" ", r["status"].upper(), r["file"], "—", r["reason"])
    with open("/tmp/draft-build-report.json", "w") as f:
        json.dump(results, f, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
