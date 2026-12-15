#!/usr/bin/env python3
"""Build the sethmillergolf.com blog pages from blog/posts.json.

To add a weekly post:
  1. Save the post body (the <article> contents, or a full HTML file) as
     blog/posts/<slug>.html
  2. Add an entry at the TOP of blog/posts.json (slug, title, date, excerpt, description)
  3. Run: python3 blog/build.py
It writes blog/index.html and blog/<slug>/index.html for every post, using the
site's header/footer from season-log.html, and adds the Blog nav link to the
other pages if it is missing.
"""
import json, re, html, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BLOG = ROOT / "blog"
SITE = "https://sethmillergolf.com"

template = (ROOT / "season-log.html").read_text()
head_tpl = template[: template.index("  <main>")]
foot_tpl = template[template.index("  <footer"):]
foot_tpl = foot_tpl.replace('  <script src="progress.js?v=17"></script>\n', "")

def rel(fragment, prefix, current_blog):
    # Rewrite root-relative links/assets for pages nested under /blog/
    def fix(m):
        attr, url = m.group(1), m.group(2)
        if re.match(r"(https?:|mailto:|#|//)", url):
            return m.group(0)
        return f'{attr}="{prefix}{url}"'
    out = re.sub(r'(href|src|data-enlarge)="([^"]+)"', fix, fragment)
    out = out.replace(' aria-current="page"', "")
    if current_blog:
        out = out.replace(f'href="{prefix}blog/">Blog<', f'href="{prefix}blog/" aria-current="page">Blog<')
    return out

def add_nav(fragment, prefix):
    # insert Blog link after Season Log in header and footer navs
    link = f'<a href="{prefix}blog/">Blog</a>'
    if ">Blog</a>" in fragment:
        return fragment
    return re.sub(r'(<a href="[^"]*season-log\.html"(?: aria-current="page")?>Season Log</a>)',
                  lambda m: m.group(1) + "\n        " + link, fragment)

def page(prefix, title, desc, canonical, ogtype, main, current_blog=True):
    h = head_tpl
    h = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>", h)
    h = re.sub(r'<meta name="description" content="[^"]*" />', f'<meta name="description" content="{html.escape(desc)}" />', h)
    h = re.sub(r'<meta property="og:title" content="[^"]*" />', f'<meta property="og:title" content="{html.escape(title)}" />', h)
    h = re.sub(r'<meta property="og:description" content="[^"]*" />', f'<meta property="og:description" content="{html.escape(desc)}" />', h)
    h = re.sub(r'<meta property="og:type" content="[^"]*" />', f'<meta property="og:type" content="{ogtype}" />', h)
    h = re.sub(r'<meta property="og:url" content="[^"]*" />', f'<meta property="og:url" content="{canonical}" />', h)
    h = rel(h, prefix, False)
    h = h.replace('</head>', f'  <link rel="canonical" href="{canonical}" />\n  <link rel="stylesheet" href="{prefix}blog/blog.css?v=1" />\n</head>')
    h = add_nav(h, prefix)
    if current_blog:
        h = h.replace(f'<a href="{prefix}blog/">Blog</a>', f'<a href="{prefix}blog/" aria-current="page">Blog</a>', 1)
    f = rel(foot_tpl, prefix, False)
    f = add_nav(f, prefix)
    return h + main + "\n" + f

def fmt(d):
    dt = datetime.date.fromisoformat(d)
    return dt.strftime("%B ") + str(dt.day) + dt.strftime(", %Y")

def body_of(slug):
    src = (BLOG / "posts" / f"{slug}.html").read_text()
    m = re.search(r"<article[^>]*>(.*)</article>", src, re.S)
    body = m.group(1) if m else src
    body = re.sub(r"\s*<h1>.*?</h1>", "", body, count=1, flags=re.S)
    return body.strip()

posts = json.loads((BLOG / "posts.json").read_text())
posts = sorted(posts, key=lambda p: p["date"], reverse=True)

# Index
cards = []
for p in posts:
    cards.append(f'''        <article class="blog-card">
          <p class="blog-meta"><time datetime="{p["date"]}">{fmt(p["date"])}</time></p>
          <h2><a href="{p["slug"]}/">{html.escape(p["title"])}</a></h2>
          <p>{html.escape(p["excerpt"])}</p>
          <a class="blog-read" href="{p["slug"]}/">Read the post &rarr;</a>
        </article>''')
index_main = f'''  <main>
    <section class="page-hero page-hero-log page-hero-blog">
      <div class="wrap">
        <p class="eyebrow">Blog</p>
        <h1 class="display">From the <span>course.</span></h1>
        <p class="ledger-updated">Notes from the season: practice, rounds, and lessons along the way.</p>
      </div>
    </section>

    <section class="section-ledger section-blog">
      <div class="wrap">
        <div class="blog-list">
{chr(10).join(cards)}
        </div>
      </div>
    </section>
  </main>
'''
(BLOG / "index.html").write_text(page("../", "Blog — Seth Miller Golf",
    "Blog posts from Seth Miller, an Army veteran golfer in Southern Arizona, on practice, rounds, and the season.",
    f"{SITE}/blog/", "website", index_main))

# Posts
for i, p in enumerate(posts):
    newer = posts[i - 1] if i > 0 else None
    older = posts[i + 1] if i + 1 < len(posts) else None
    nav = []
    if older:
        nav.append(f'<a href="../{older["slug"]}/">&larr; {html.escape(older["title"])}</a>')
    nav.append('<a href="../">All posts</a>')
    if newer:
        nav.append(f'<a href="../{newer["slug"]}/">{html.escape(newer["title"])} &rarr;</a>')
    main = f'''  <main>
    <section class="page-hero page-hero-log page-hero-blog page-hero-post">
      <div class="wrap">
        <p class="eyebrow"><a href="../">Blog</a></p>
        <h1 class="display post-title">{html.escape(p["title"])}</h1>
        <p class="ledger-updated"><time datetime="{p["date"]}">{fmt(p["date"])}</time></p>
      </div>
    </section>

    <section class="section-ledger section-blog">
      <div class="wrap">
        <article class="blog-post">
{body_of(p["slug"])}
        </article>
        <nav class="blog-pager" aria-label="More posts">
          {"".join(nav)}
        </nav>
      </div>
    </section>
  </main>
'''
    d = BLOG / p["slug"]
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(page("../../", f'{p["title"]} — Seth Miller Golf',
        p.get("description", p["excerpt"]), f'{SITE}/blog/{p["slug"]}/', "article", main))

# Blog link on the other site pages
for name in ["index.html", "ledger.html", "season-log.html", "shop.html", "tournaments.html"]:
    f = ROOT / name
    t = f.read_text()
    n = add_nav(t, "")
    if n != t:
        f.write_text(n)
print("built", len(posts), "post(s)")
