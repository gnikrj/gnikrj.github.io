"""Build index.html from profile.json + items.json. Run: python build.py

profile.json  - who I am: roles, bio, stats, how I work, experience, stack, education
items.json    - projects. Fields: title, category, status, date, url, summary, tags,
                optional image, snippet (terminal lines shown when there is no image),
                lead (the one featured project: console / try / proof links),
                draft (hide). A project without url shows as "Coming soon", no link.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
p = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
data = json.loads((ROOT / "items.json").read_text(encoding="utf-8"))
# A project shows only once it has a public link; unpublished work stays out of sight until it ships.
items = [i for i in data["items"] if not i.get("draft") and i.get("url")]
lead = next((i for i in items if i.get("lead")), None)
# Newest first within each group.
rest = sorted((i for i in items if i is not lead),
              key=lambda i: "".join(chr(255 - ord(c)) for c in i.get("date", "")))
e = html.escape
ARROW = '<span class="ext" aria-hidden="true">&#8599;</span>'


def ext(url, label, cls="btn"):
    return f'<a class="{cls}" href="{e(url)}">{e(label)} {ARROW}</a>'


def thumb(i):
    if i.get("image"):
        return f'<img src="{e(i["image"])}" alt="" loading="lazy">'
    if i.get("snippet"):
        return '<pre class="term" aria-hidden="true">' + "\n".join(e(l) for l in i["snippet"]) + "</pre>"
    return ""


STAIR = ('<svg class="stair" viewBox="0 0 64 64" aria-hidden="true"><rect class="s1" x="0" y="40" width="20" height="24"/>'
         '<rect class="s2" x="20" y="20" width="20" height="44"/><rect class="s3" x="40" y="0" width="24" height="64"/></svg>')
LANGS = ("Rust", "Python", "SQL", "Node.js", "TypeScript")


def row(i):
    lang = next((t for t in i.get("tags", []) if t in LANGS), (i.get("tags") or [""])[0])
    return f"""
      <li class="row reveal">
        <h3><a href="{e(i['url'])}">{e(i['title'])}</a></h3>
        <p>{e(i['summary'])}</p>
        <span class="tag">{e(lang)}</span>
      </li>"""


# Related projects sit together: order-to-cash right under Ledgerline, then civic data, then everything else.
GROUPS = [("cash", "More on getting paid"), ("civic", "Public data and civic work"), ("life", "Tools for everyday life")]


def group(key, name):
    mine = [i for i in rest if i.get("group", "life") == key]
    if not mine:
        return ""
    return f"""
  <section class="sec" aria-labelledby="g-{key}">
    <h2 id="g-{key}" class="label">{name}</h2>
    <ul class="rows">{''.join(row(i) for i in mine)}</ul>
  </section>"""


def stat(n, k, ok=False):
    return f'<div class="stat{" ok" if ok else ""}"><span class="n">{e(n)}</span><span class="k">{e(k)}</span></div>'


def lead_block(i):
    # 103/103 is the passing figure, so it gets seed green; every other number stays ink.
    proof = "".join(stat(n, k, "/" in n) for n, k in i.get("proof", []))
    title, _, sub = i["title"].partition(":")
    story = f'<a class="btn" href="{e(i["story"])}">Why I built it</a>' if i.get("story") else ""
    return f"""
  <section id="work" class="sec" aria-labelledby="lead-h">
    <div class="stage reveal">
      <div class="plane" aria-hidden="true"></div>
      <article class="card">
        <p class="label">Featured work · live</p>
        <h2 id="lead-h">{e(title)}</h2>
        <p class="sub">{e(sub.strip())}</p>
        <p>{e(i['summary'])}</p>
        <div class="actions">
          <a class="btn primary" href="{e(i['console'])}">Open the console</a>
          <a class="btn" href="{e(i['try'])}">Try to break it</a>
          {story}
          {ext(i['url'], 'Code')}
        </div>
        <div class="stats">{proof}</div>
      </article>
    </div>
  </section>"""


links = "".join(f'<a href="{e(l["url"])}">{e(l["label"])} {ARROW}</a>' for l in p["links"])
stats = "".join(stat(s["num"], s["label"]) for s in p["stats"])
how = "".join(f'<li class="reveal"><span class="num">{n:02d}</span><div class="t">{e(h["t"])}.</div><div class="d">{e(h["d"])}</div></li>'
              for n, h in enumerate(p["how"], 1))
exp = "".join(
    f"""<div class="job reveal"><div><h3>{e(x['org'])}</h3><span class="yrs">{e(x['years'])}</span></div>
      <div><p class="role">{e(x['role'])}</p><ul>{''.join(f'<li>{e(pt)}</li>' for pt in x['points'])}</ul></div></div>"""
    for x in p["experience"])
facts = "".join(f'<div><h3>{e(g["group"])}</h3><p>{" · ".join(e(s) for s in g["items"])}</p></div>' for g in p["stack"])
facts += '<div><h3>Education</h3><ul>' + "".join(f'<li>{e(x["t"])}, {e(x["d"])}</li>' for x in p["education"]) + "</ul></div>"
label = " · ".join(e(x) for x in p["headline"].split(" / "))

groups = "".join(group(*g) for g in GROUPS)

REVEAL_JS = """<script>
document.documentElement.classList.add('js');
(function(){
  var els = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) {
    els.forEach(function(el){ el.classList.add('in'); }); return;
  }
  var io = new IntersectionObserver(function(entries){
    var k = 0;
    entries.forEach(function(en){
      if (!en.isIntersecting) return;
      en.target.style.transitionDelay = (k++ * 90) + 'ms';
      en.target.classList.add('in'); io.unobserve(en.target);
    });
  }, { rootMargin: '0px 0px -8% 0px' });
  els.forEach(function(el){ io.observe(el); });
})();
</script>"""

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p['name'])}: finance operations and AI</title>
<meta name="description" content="{e(p['tagline'])}">
<link rel="canonical" href="{e(p['site'])}/">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:url" content="{e(p['site'])}/">
<meta property="og:title" content="{e(p['name'])}: finance operations and AI">
<meta property="og:description" content="{e(p['tagline'])}">
<meta property="og:image" content="{e(p['site'])}/img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(p['name'])}: finance operations and AI">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/tokens.css">
<link rel="stylesheet" href="/style.css">
</head>
<body data-theme="light">
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
  <a class="brand" href="/">{STAIR}<span>{e(p['name'])}<span class="dot"></span></span></a>
  <nav aria-label="Sections"><a href="#work">Work</a>{'<a href="#how">How I work</a>' if p.get('show_how') else ''}<a href="#experience">Experience</a>{f'<a href="{e(p["resume"])}">Resume</a>' if p.get('resume') else ''}{links}</nav>
</div></header>
<main id="main">
  <div class="wrap">
  <section class="hero">
    <div>
      <p class="label">{label}</p>
      <h1>{e(p['name'])}</h1>
      <p class="lead">{e(p['bio'])}</p>
      <div class="links"><a href="#work">See the work <span class="ext">&rarr;</span></a>{f'<a href="{e(p["resume"])}">Resume (PDF)</a>' if p.get('resume') else ''}</div>
    </div>
    <div class="art">{STAIR}<div class="meta">{e(p.get('career_line', ''))}</div></div>
  </section>
  <div class="stats">{stats}</div>
{lead_block(lead) if lead else ''}
{groups}
  <section class="sec">
    <p class="note">Everything here uses public or synthetic data. No employer code or data.</p>
  </section>
  </div>
{f"""  <div class="intertitle" data-theme="dark" role="note"><p><span class="mark" aria-hidden="true"></span>{e(p['intertitle'])}</p></div>
""" if p.get('intertitle') else ''}
{f"""  <section id="how" class="room" data-theme="dark" aria-labelledby="how-h"><div class="wrap">
    <h2 id="how-h" class="label">How I work</h2>
    <ol>{how}</ol>
  </div></section>
""" if p.get('show_how') else ''}
  <div class="wrap">
  <section id="experience" class="sec" aria-labelledby="exp-h">
    <h2 id="exp-h" class="label">Experience</h2>
    {exp}
    <div class="facts">{facts}</div>
  </section>

  <section class="sec" aria-labelledby="beyond-h">
    <h2 id="beyond-h" class="label">Beyond work</h2>
    <p class="prose">{e(p['beyond'])}</p>
  </section>
  </div>
</main>
<footer><div class="wrap"><span>&copy; 2026 {e(p['name'])} · Durham, NC</span></div></footer>
{REVEAL_JS}
</body>
</html>
"""
(ROOT / "index.html").write_text(page, encoding="utf-8")
print(f"Wrote index.html: lead={'yes' if lead else 'no'}, {len(rest)} more projects")
