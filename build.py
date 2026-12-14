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
# Work first, newest first; civic projects after; projects not yet public last.
rest = sorted((i for i in items if i is not lead),
              key=lambda i: (not i.get("url"), i.get("category") == "Civic data", "".join(chr(255 - ord(c)) for c in i.get("date", ""))))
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


def card(i):
    live = bool(i.get("url"))
    tags = " · ".join(e(x) for x in i.get("tags", [])[:4])
    status = "" if i.get("status") in ("Complete", "Live") else f'<span class="status">{e(i.get("status", ""))}</span>'
    title = f'<a href="{e(i["url"])}">{e(i["title"])}</a>' if live else e(i["title"])
    return f"""
      <article class="card{'' if live else ' is-soon'}">
        <p class="eyebrow">{e(i['category'])}{status}</p>
        <h3>{title}</h3>
        <p class="summary">{e(i['summary'])}</p>
        <p class="tags">{tags}</p>
      </article>"""


def lead_block(i):
    proof = "".join(f'<div class="stat"><span class="num">{e(n)}</span><span class="lbl">{e(l)}</span></div>' for n, l in i.get("proof", []))
    title, _, sub = i["title"].partition(":")
    return f"""
  <section id="work" class="lead" aria-labelledby="lead-h">
    <p class="eyebrow accent">Featured project · live</p>
    <div class="lead__grid">
      <div>
        <h2 id="lead-h">{e(title)}<span class="lead__sub">{e(sub.strip())}</span></h2>
        <p class="summary">{e(i['summary'])}</p>
        <div class="actions">
          <a class="btn primary" href="{e(i['console'])}">Open the console</a>
          <a class="btn" href="{e(i['try'])}">Try to break it</a>
          {ext(i['url'], 'Code')}
        </div>
      </div>
      <a class="lead__shot" href="{e(i['console'])}" aria-label="Open the Ledgerline console">{thumb(i)}</a>
    </div>
    <div class="stats">{proof}</div>
  </section>"""


links = "".join(ext(l["url"], l["label"], "navlink") for l in p["links"])
stats = "".join(f'<div class="stat"><span class="num">{e(s["num"])}</span><span class="lbl">{e(s["label"])}</span></div>' for s in p["stats"])
how = "".join(f'<div class="step"><span class="n">{n:02d}</span><h3>{e(h["t"])}</h3><p>{e(h["d"])}</p></div>' for n, h in enumerate(p["how"], 1))
exp = "".join(
    f"""<details class="job"{' open' if n == 0 else ''}><summary><span class="org">{e(x['org'])}</span>
      <span class="role">{e(x['role'])}</span><span class="yrs">{e(x['years'])}</span></summary>
      <ul>{''.join(f'<li>{e(pt)}</li>' for pt in x['points'])}</ul></details>"""
    for n, x in enumerate(p["experience"]))
stack = "".join(f'<div class="sgroup"><h3>{e(g["group"])}</h3><p>{" · ".join(e(s) for s in g["items"])}</p></div>' for g in p["stack"])
edu = "".join(f'<li><strong>{e(x["t"])}</strong> <span>{e(x["d"])}</span></li>' for x in p["education"])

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
<meta property="og:image:alt" content="{e(p['name'])}: finance operations and AI for finance teams">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
  <a class="brand" href="#">{e(p['name'])}</a>
  <nav aria-label="Sections"><a href="#work">Work</a><a href="#how">How I work</a><a href="#experience">Experience</a>{links}</nav>
</div></header>
<main id="main" class="wrap">
  <section class="hero">
    {f'<p class="eyebrow accent">{e(p["eyebrow"])}</p>' if p.get('eyebrow') else ''}
    <h1>{e(p['name'])}</h1>
    <p class="lede">{' <span class="sep" aria-hidden="true">/</span> '.join(f'<span class="nw">{e(x)}</span>' for x in p['headline'].split(' / '))}</p>
    <p class="bio">{e(p['bio'])}</p>
    <div class="stats">{stats}</div>
  </section>
{lead_block(lead) if lead else ''}
  <section aria-labelledby="more-h">
    <h2 id="more-h">More work</h2>
    <div class="grid">{''.join(card(i) for i in rest)}</div>
    <p class="note">Everything here uses public or synthetic data. No employer code or data.</p>
  </section>

  <section id="how" aria-labelledby="how-h">
    <h2 id="how-h">How I work</h2>
    <div class="steps">{how}</div>
  </section>

  <section id="experience" aria-labelledby="exp-h">
    <h2 id="exp-h">Experience</h2>
    {exp}
    <div class="stack">{stack}</div>
    <ul class="edu">{edu}</ul>
  </section>

  <section aria-labelledby="beyond-h">
    <h2 id="beyond-h">Beyond work</h2>
    <p class="prose">{e(p['beyond'])}</p>
  </section>
</main>
<footer class="wrap">&copy; 2026 {e(p['name'])} · Durham, NC</footer>
</body>
</html>
"""
(ROOT / "index.html").write_text(page, encoding="utf-8")
print(f"Wrote index.html: lead={'yes' if lead else 'no'}, {len(rest)} more projects")
