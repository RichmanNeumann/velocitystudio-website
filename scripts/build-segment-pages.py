"""Build the segment landing pages from the homepage.

    python scripts/build-segment-pages.py

Writes adu.html, fire-rebuild.html, stalled-permit.html and new-home.html at the
repo root (served as /adu, /fire-rebuild, /stalled-permit, /new-home through
cleanUrls). Each page reuses, verbatim from index.html: the <head> (CSS, GTM,
GA4, Meta Pixel, utm_* attribution capture), the hero picture grid, the
"What is included" sheet index, the pricing rows it shows, the FAQ answers it
shows, the whole address form with its scripts (D12 documents question, value
tiers), and the footer scripts. Only the words around them are page-specific
and live in this file.

Re-run this script after any change to index.html so the pages stay in step,
and commit the regenerated pages with the change. The script stops with an
error if a block it copies can no longer be found.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "index.html"


def fail(msg):
    sys.exit("build-segment-pages: " + msg)


html = SRC.read_text(encoding="utf-8")
EOL = "\r\n" if "\r\n" in html else "\n"
html = html.replace("\r\n", "\n")


def between(start, end):
    i = html.find(start)
    if i < 0:
        fail("marker not found: " + start)
    j = html.find(end, i + len(start))
    if j < 0:
        fail("end marker not found: " + end)
    return html[i:j]


def block(tag, start_pattern):
    """The element whose opening tag matches start_pattern, through its matching close tag."""
    m = re.search(start_pattern, html)
    if not m:
        fail("block not found: " + start_pattern)
    i = m.start()
    depth = 0
    for t in re.finditer(r"<(/?)" + tag + r"\b[^>]*>", html[i:]):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return html[i : i + t.end()]
    fail("unclosed block: " + start_pattern)


def group(title):
    return block("div", r'<div class="group[^"]*">\s*<header><h3>' + re.escape(title) + r"</h3>")


def grow(label):
    """One pricing row from the homepage, by its size label."""
    m = re.search(r'<div class="grow"><span class="gsz">' + re.escape(label) + r"\b.*?</div>", html)
    if not m:
        fail("pricing row not found: " + label)
    return m.group(0)


def faq(summary):
    return block("details", r"<details>\s*<summary>" + re.escape(summary) + r"</summary>")


def must_contain(snippet, label):
    if snippet not in html:
        fail("homepage text changed, check the page copy that repeats it: " + label)


# ─── Shared pieces, copied from the homepage ───────────────────────────────
HEAD = html[: html.index("</head>")]
BODY_OPEN = between("<body>", "<!-- ══════════════════════════════════════ NAV ══ -->")
HGRID = block("div", r'<div class="hgrid" aria-hidden="true">')
SET_SECTION = between("<!-- ══════════════════════════════════════ 4. WHAT IS INCLUDED ══ -->",
                      "<!-- ══════════════════════════════════════ 5. HOW IT WORKS ══ -->")
HOW_SECTION = between("<!-- ══════════════════════════════════════ 5. HOW IT WORKS ══ -->",
                      "<!-- ══════════════════════════════════════ 6. STALLED PERMITS ══ -->")
FORM_SECTION = between("<!-- ══════════════════════════════════════ 8. GET YOUR RUNDOWN ══ -->",
                       "<!-- ══════════════════════════════════════ FOOTER ══ -->")
FOOTER_AND_TAIL = html[html.index("<!-- ══════════════════════════════════════ FOOTER ══ -->"):]
# The homepage "Getting your inputs ready" list still carries a placeholder
# for a how-to video link; leave that one line off the segment pages.
HOW_SECTION = re.sub(r'\s*<li>[^<]*(?:<(?!/li>)[^<]*)*class="ph".*?</li>', "", HOW_SECTION)
HOW_STEP4 = "<p>From 5 business days after we start. Larger projects take longer."
if HOW_SECTION.count(HOW_STEP4) != 1:
    fail("delivery step not found in How it works")
# The fire-rebuild page shows homes only, which start at 8 business days.
HOW_SECTION_HOMES = HOW_SECTION.replace(HOW_STEP4, "<p>From 8 business days after we start. Larger homes take longer.")
ADDONS = block("details", r'<details class="more">\s*<summary>Add-ons and pre-permit approvals</summary>')
CALL_FIGURE = block("figure", r'<figure class="split-img wide kb" id="callScene">')
PAIN_FIGURE = block("figure", r'<figure class="split-img kb">\s*<video class="clip" src="images/home/pain-desk.mp4"')
RICHMAN_PHOTO = '<div class="bio-photo"><img src="images/home/richman.jpg" alt="Richman Neumann, founder of Velocity Studio" loading="lazy"/></div>'
must_contain(RICHMAN_PHOTO, "bio photo")

# Claims these pages repeat word for word from the homepage. If the homepage
# wording changes, the build stops so the page copy is checked too.
STALLED_CLAIM = ("Stalled permits vary in how complete they are, but we can usually pick up the open round "
                 "of plan check comments in 3 to 5 business days, and then drive the permit to the finish line from there.")
PAY_TERMS = "20% deposit to start, 60% when we deliver the permit set, and 20% when you get your permit."
must_contain(STALLED_CLAIM, "stalled-permit pickup claim")
must_contain(PAY_TERMS, "payment terms")
must_contain("Fees follow local market rates.", "local market rates")
must_contain("Business days, counted from the day we start.", "business days")
must_contain("From 5 business days after we start. Larger projects take longer.", "delivery timeline, from N business days")
must_contain("from a 1,800 sq ft fire rebuild in the Palisades to a six-story mixed-use building in Los Altos", "where we have drawn")
must_contain("your architect answers within 3 business days until the permit issues", "plan check response time")

# Page-only styles: the homepage keeps its one-line title on wide screens; the
# segment titles are longer, so they wrap.
SEG_STYLE = """  <style>
    @media (min-width: 900px) { .hero-title { white-space: normal; max-width: 980px; margin-left: auto; margin-right: auto; } }
    .value-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: 26px auto 0; max-width: 980px; }
    .value-card { background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.14); border-radius: var(--r); padding: 18px 18px 16px; }
    .value-card b { display: block; font-size: 1.05rem; font-weight: 800; margin-bottom: 6px; color: #fff; }
    .value-card p { font-size: .95rem; line-height: 1.5; color: rgba(255,255,255,.78); }
    @media (max-width: 760px) { .value-row { grid-template-columns: 1fr; } }
    .hint { background: rgba(255,255,255,.08); border-left: 3px solid var(--gold-lt); border-radius: 6px; padding: 12px 14px; margin-top: 14px; font-size: .95rem; line-height: 1.5; color: rgba(255,255,255,.88); }
    .proof-fig { margin: 0; }
    .proof-fig img { width: 100%; aspect-ratio: 3/2; object-fit: cover; border-radius: var(--r); box-shadow: var(--sh); }
    .proof-fig figcaption { font-size: .88rem; color: var(--muted); margin-top: 8px; }
    .seg-links { display: flex; flex-wrap: wrap; gap: 6px 18px; margin-top: 14px; font-size: .88rem; }
    .seg-links a { color: rgba(255,255,255,.7); text-decoration: underline; }
  </style>
"""

SEGMENT_LINKS = [
    ("/", "Home"),
    ("/adu", "ADUs and conversions"),
    ("/fire-rebuild", "Fire rebuilds"),
    ("/stalled-permit", "Stalled permits"),
    ("/new-home", "New homes"),
]


def head_for(p):
    h = HEAD
    h = re.sub(r"<title>.*?</title>", "<title>" + p["title"] + "</title>", h, count=1)
    h = re.sub(r'<meta name="description" content="[^"]*" />',
               '<meta name="description" content="' + p["description"] + '" />', h, count=1)
    h = re.sub(r'<link rel="canonical" href="[^"]*" />',
               '<link rel="canonical" href="https://velocitystud.io/' + p["slug"] + '" />', h, count=1)
    for k in ("title", "description"):
        if p[k] not in h:
            fail("could not set " + k + " for " + p["slug"])
    return h + SEG_STYLE + "  <script>window.VS_LANDING = '" + p["slug"] + "';</script>\n"


def nav_for(p):
    links = "\n".join('        <a href="#%s">%s</a>' % (a, t) for a, t in p["nav"])
    return """<!-- ══════════════════════════════════════ NAV ══ -->
<nav class="nav" id="nav">
  <div class="container">
    <div class="nav-inner">
      <a href="/" aria-label="Velocity Studio">
        <img src="images/VS_Logo.png" alt="Velocity Studio" style="height:52px;width:auto"
             onerror="this.style.display='none';this.nextElementSibling.style.display='block'"/>
        <span class="nav-logo-text" style="display:none">Velocity <span>Studio</span></span>
      </a>
      <div class="nav-links">
%s
      </div>
      <a href="#qualify" class="btn btn-teal">Get your price</a>
    </div>
  </div>
</nav>
""" % links


def hero_for(p):
    stops = "\n".join('            <li class="%s"><b>%s</b><span>%s</span></li>' % (c, b, s)
                      for c, (b, s) in zip(("vs-top", "vs-mid", "vs-bot"), p["stops"]))
    return """
<!-- ══════════════════════════════════════ 1. HERO ══ -->
<section class="hero">
  <div class="container">
    <h1 class="hero-title">%(h1)s</h1>
    <div class="hero-grid">
      <div>
        <div class="vspec" aria-label="%(stops_label)s">
          <div class="vspec-bar" aria-hidden="true"></div>
          <ol class="vspec-stops">
%(stops)s
          </ol>
        </div>
        <p class="spec-cap">%(cap)s</p>
        <p class="hero-sub">%(sub)s</p>
        <a href="#qualify" class="btn btn-teal btn-lg">%(cta)s <span class="arr">→</span></a>
        <p class="hero-micro">A short form, then a personal email with your exact price and path to permit.</p>
        <p class="hero-micro" style="margin-top:6px">We design and permit. We do not build, but we can connect you with builders in your area.</p>
      </div>
      <div>
        %(hgrid)s
      </div>
    </div>
  </div>
</section>
<div class="divider"></div>
""" % dict(p["hero"], stops=stops, hgrid=HGRID)


def problem_for(p):
    cards = "\n".join("""      <div class="pain-card">
        <span class="pain-who">%s</span>
        <ul class="bullets bullets-red">
%s
        </ul>
      </div>""" % (who, "\n".join("          <li>%s</li>" % li for li in items)) for who, items in p["problem"]["cards"])
    return """
<!-- ══════════════════════════════════════ 2. THE PROBLEM ══ -->
<section class="sec sec-white" id="problem">
  <div class="container">
    <div class="split">
      %(fig)s
      <div class="split-text">
        <span class="eyebrow eyebrow-red">%(eyebrow)s</span>
        <h2>%(h2)s</h2>
        %(lead)s
      </div>
    </div>
    <div class="pain-cards">
%(cards)s
    </div>
  </div>
</section>
""" % dict(p["problem"], fig=PAIN_FIGURE, cards=cards)


def bio(line):
    return """    <div class="bio-row">
      %s
      <div>
        <div class="bio-name">Richman Neumann, AIA, LEED AP</div>
        <div class="bio-title">Licensed architect, California (license C-35973). Founder of Velocity Studio.</div>
        <p class="bio-line">%s</p>
      </div>
    </div>""" % (RICHMAN_PHOTO, line)


BIO_LINE = ("I review and stamp every set. One production architect works on your project, and only yours, "
            "and emails you every business day until it is out the door. A California licensed structural "
            "engineer stamps the structural sheets when your city requires it.")
must_contain(BIO_LINE, "bio line")


def solution_for(p):
    s = p["solution"]
    bullets = "\n".join("          <li><b>%s</b> %s</li>" % b for b in s["bullets"])
    return """
<!-- ══════════════════════════════════════ 3. THE SOLUTION AND PROOF ══ -->
<section class="sec" id="solution">
  <div class="container">
    <div class="split split-flip">
      %(fig)s
      <div class="split-text">
        <span class="eyebrow">%(eyebrow)s</span>
        <h2>%(h2)s</h2>
        <p class="lead">%(lead)s</p>
        <ul class="bullets">
%(bullets)s
        </ul>
      </div>
    </div>
%(proof)s
%(bio)s
  </div>
</section>
""" % dict(s, fig=s.get("figure", CALL_FIGURE), bullets=bullets, proof=s.get("proof", ""), bio=bio(BIO_LINE))


def value_for(p):
    v = p["value"]
    cards = "\n".join('      <div class="value-card"><b>%s</b><p>%s</p></div>' % c for c in v["cards"])
    return """
<!-- ══════════════════════════════════════ 4. PRICE, SPEED AND VALUE ══ -->
<section class="sec sec-forest" id="pricing">
  <div class="container">
    <div class="sec-hd">
      <span class="eyebrow">%(eyebrow)s</span>
      <h2>%(h2)s</h2>
      <p>%(intro)s</p>
    </div>
%(body)s
    <div class="value-row">
%(cards)s
    </div>
%(after)s
  </div>
</section>
""" % dict(v, cards=cards, after=v.get("after", ""))


def faq_for(p):
    items = "\n".join("      " + x for x in p["faq"])
    return """
<!-- ══════════════════════════════════════ 6. ANSWERS ══ -->
<section class="sec sec-dark" id="answers">
  <div class="container narrow">
    <div class="sec-hd">
      <span class="eyebrow">Straight answers</span>
      <h2>%s</h2>
    </div>
    <div class="faq">
%s
    </div>
  </div>
</section>
""" % (p["faq_h2"], items)


def new_faq(q, a):
    return "<details>\n        <summary>%s</summary>\n        <p>%s</p>\n      </details>" % (q, a)


def form_for(p):
    f = FORM_SECTION
    m = re.search(r'<div class="q-text">.*?</div>', f, re.S)
    if not m:
        fail("form intro not found")
    q = """<div class="q-text">
        <span class="eyebrow">Get your rundown</span>
        <h2>%s</h2>
        <p>%s</p>
        <p>No call required. If you want to talk it through after you read it, the email has a link to book 15 minutes.</p>
        <p class="hint">%s</p>
      </div>""" % (p["form"]["h2"], p["form"]["intro"], p["form"]["hint"])
    return f[: m.start()] + q + f[m.end():]


def footer_for(p):
    f = FOOTER_AND_TAIL
    links = "\n".join('        <a href="%s">%s</a>' % (h, t) for h, t in SEGMENT_LINKS if h != "/" + p["slug"])
    f2 = re.sub(r'<nav class="footer-links">.*?</nav>',
                '<nav class="footer-links">\n        <a href="#pricing">Price and speed</a>\n        <a href="#answers">Answers</a>\n        <a href="#qualify">Get your price</a>\n      </nav>',
                f, count=1, flags=re.S)
    f2 = f2.replace('<div class="footer-bottom">',
                    '<nav class="seg-links" aria-label="Project types">\n%s\n    </nav>\n    <div class="footer-bottom">' % links, 1)
    if f2 == f or "seg-links" not in f2:
        fail("footer not found")
    return f2


def page(p):
    parts = [head_for(p), "</head>\n", BODY_OPEN, nav_for(p), hero_for(p), problem_for(p), solution_for(p),
             value_for(p)]
    parts += p.get("middle", [])
    parts += [faq_for(p), "\n", form_for(p), footer_for(p)]
    out = "".join(parts)
    if "—" in out or "–" in out.replace("content: '–'", ""):
        fail(p["slug"] + ": an em or en dash slipped into the page")
    if 'class="ph"' in out:
        fail(p["slug"] + ": a placeholder slipped into the page")
    return out.replace("\n", EOL)


# ─── Page copy ─────────────────────────────────────────────────────────────
PAGES = []

# 3a. ADUs and conversions
PAGES.append(dict(
    slug="adu",
    title="ADU permit sets from 5 business days. Velocity Studio, California.",
    description=("Stamped, permit-ready plans for detached ADUs, attached ADUs, and garage conversions anywhere in "
                 "California. ADUs from 5 business days and $6K. Fees follow local market rates."),
    nav=[("problem", "Sound familiar"), ("solution", "How we do it"), ("pricing", "Price and speed"),
         ("how", "How it works"), ("answers", "Answers")],
    hero=dict(
        h1="Your ADU, <em>permit-ready in days.</em>",
        stops_label="ADU sizes, largest to smallest",
        cap=("Detached, attached, two-story, or a conversion of a garage or part of the house. Priced by size "
             "and location."),
        sub="Stamped by a California licensed architect. Structural, MEP, and Title 24 included.",
        cta="Get your ADU price and permit path",
    ),
    stops=[("1,200 sq ft ADU", "From 7 business days · $8K to $12K"),
           ("800 sq ft ADU", "From 6 business days · $6K to $10K"),
           ("Garage conversion", "From 5 business days · $6K to $9K")],
    problem=dict(
        eyebrow="Sound familiar?",
        h2="You want the space soon. The drawings should not take months.",
        lead=('<p class="lead">You want a unit for your parents, privacy for a grown child, or a place to rent '
              'out. Then the designer takes weeks to reply, the price moves, and nobody can tell you what the '
              'city will ask for.</p>'),
        cards=[
            ("What owners worry about", [
                "<b>Time.</b> The last firm was very slow. I lost months waiting on drawings.",
                "<b>Cost.</b> I need a number I can plan around, and I do not want the price to go up after I sign.",
                "<b>The unknowns.</b> Do I need a survey? A soils report? Sprinklers? Will the city want a hearing?",
            ]),
            ("What it costs to wait", [
                "<b>Rent.</b> If the unit is for rent, every month the drawings take is a month it cannot earn.",
                "<b>Family.</b> If it is for family, it is another month they wait for the space.",
                "<b>Your time.</b> You end up chasing the designer for the next step instead of the other way around.",
            ]),
        ],
    ),
    solution=dict(
        eyebrow="How we do it",
        h2="One team draws, engineers, and stamps your ADU, ready to submit from 5 business days.",
        lead=("Walls, roofs, kitchens, baths, details, and structure are already in "
              "our library, so we fit them to your lot and your layout instead of starting from a blank sheet."),
        bullets=[
            ("A real price first.", "Send your address and Richman, our founding architect, emails you our price, "
             "the city's fees, a construction ballpark, and your path to permit, usually within one business day."),
            ("Your layout, sketched with you.", "On the first call we find the buildable area of your lot and sketch "
             "the layout with you on a shared screen. Bring a plan you like, or start from nothing."),
            ("Everything in one set.", "Architecture, structural, MEP, and Title 24 in one contract. No separate "
             "engineer or energy consultant to hire."),
            ("Scope in writing before you pay.", "If your lot needs a survey or another report, our first email "
             "says so, and we can ask local firms for quotes right away."),
            ("Plan check handled.", "When the city sends comments, your architect answers within 3 business days "
             "until the permit issues."),
        ],
    ),
    value=dict(
        eyebrow="Price and speed",
        h2="ADU permit sets from $6K, ready to submit from 5 business days.",
        intro=("Priced by size and location. Fees follow local market rates, so your free rundown gives the fee "
               "for your property. Business days, counted from the day we start. " + PAY_TERMS),
        body='    <div class="groups">\n      %s\n      %s\n    </div>' % (
            group("ADU"),
            '<div class="group">\n        <header><h3>Conversion</h3><span class="grange">inside existing walls · from 5 business days</span></header>\n        '
            + grow("Garage or interior ADU conversion")
            + '\n        <div class="gfoot">Scope is confirmed in writing, before you pay.</div>\n      </div>'),
        cards=[
            ("Your set from 5 business days.", "Your permit-ready set can be done from 5 business days after we start. Larger ADUs take longer."),
            ("One contract covers it.", "Architecture, structural, MEP, and Title 24 come in one fee range, so you are not paying "
             "three firms."),
            ("The scope is set before you pay.", "Scope is confirmed in writing before you pay, and design changes after sign-off are "
             "quoted before we start them."),
        ],
    ),
    middle=[SET_SECTION, HOW_SECTION],
    faq_h2="What owners ask about ADUs.",
    faq=[
        faq("Does the timeline include the city's review?"),
        faq("Is the price the whole price?"),
        faq("Do I need a survey before I contact you?"),
        new_faq("Can I convert my garage into an ADU?",
                "Yes. A garage or interior ADU conversion inside the existing walls is $6K to $9K and from 5 business "
                "days, priced by location. Our first email tells you which documents your city needs, if any."),
        faq("Why not my city's free pre-approved ADU plans?"),
        faq("Can I change things?"),
        faq("Do you build it, or find me a contractor?"),
    ],
    form=dict(
        h2="Your ADU price and path to permit, by email.",
        intro=("Tell us about the property and the ADU you want. We research your parcel and your city's rules, "
               "and <b>Richman, our founding architect, emails you personally</b> with our price, the city's "
               "fees, a construction ballpark, and every approval you need, in order."),
        hint=("Already have a survey or plans of the house? Check them under \"Which of these do you already "
              "have?\" They can help us start sooner."),
    ),
))

# 3b. Fire rebuilds
PAGES.append(dict(
    slug="fire-rebuild",
    title="Fire rebuild permit sets for the Palisades, Altadena, and Malibu. Velocity Studio.",
    description=("Stamped, permit-ready drawings to rebuild a home lost in the Palisades or Eaton fire. We check "
                 "the like-for-like path for your parcel. Homes from 8 business days, by size. Fees follow "
                 "local market rates."),
    nav=[("problem", "Where you are"), ("solution", "How we help"), ("pricing", "Price and speed"),
         ("how", "How it works"), ("answers", "Answers")],
    hero=dict(
        h1="Rebuilding after the fire? <em>Permit-ready plans in days.</em>",
        stops_label="Home sizes, largest to smallest",
        cap=("Like-for-like or larger, in the Palisades, Malibu, and Altadena. Priced by size and location."),
        sub="Stamped by a California licensed architect. Structural, MEP, and Title 24 included.",
        cta="Get your rebuild price and permit path",
    ),
    stops=[("4,000 sq ft home", "From 10 business days · $17K to $27K"),
           ("2,500 sq ft home", "From 9 business days · $15K to $24K"),
           ("1,800 sq ft home", "From 8 business days · $13K to $20K")],
    problem=dict(
        eyebrow="Where most owners are",
        h2="You lost your home. Now every step of the rebuild feels slow.",
        lead=('<p class="lead">Many owners we talk to want to rebuild what they had, on the same lot, without new '
              'hearings. Then they find the drawings alone can take months, and the rules change from one side '
              'of a city line to the other.</p>'),
        cards=[
            ("What owners ask us", [
                "<b>The path.</b> Can I rebuild what we had without a coastal permit or design review?",
                "<b>The size.</b> Can I add space and still count as like-for-like?",
                "<b>The cost.</b> Costs are pushing people out. I need to know what the drawings and the build will cost.",
                "<b>The city.</b> How hard will the city be? Who has to sign off?",
            ]),
            ("If you need to show progress", [
                "<b>A date to meet.</b> If you need to show rebuild progress by a certain date, a slow designer is a real problem.",
                "<b>An honest answer.</b> Put your date in the form. We will tell you plainly whether we can meet it.",
                "<b>What we cannot say.</b> We cannot tell you what your insurer or a benefit program will accept. We can share the drawings and our schedule with whoever you work with.",
            ]),
        ],
    ),
    solution=dict(
        eyebrow="How we help",
        h2="We know the City and County rebuild paths, and we draw the whole set in days.",
        lead=("The City of Los Angeles, Malibu, and LA County (for Altadena) each run their own fire-rebuild "
              "rules under the state's emergency orders, and their size limits differ. We check "
              "which one covers your lot before you pay anything."),
        bullets=[
            ("The like-for-like path, checked first.", "In general, a home rebuilt close to its old size and "
             "place gets the simplest path, without the environmental review that slows other projects down. "
             "Near the coast, it can also skip the coastal permit. We check your parcel and tell you in our first email whether "
             "your plan fits that path, or what it takes to add space. These rules come from emergency orders that "
             "can change, and the city or county makes the final call."),
            ("Rebuilds we have drawn.", "We have drawn rebuilds in the Palisades and in Altadena, and we have "
             "worked through LA County's fire-rebuild plan check comments on our Altadena work, item by item."),
            ("Your old house as a starting point.", "Old plans, a past permit, photos, or a survey all help us "
             "match what was there. Send whatever you have. None is fine too."),
            ("Everything in one set.", "Architecture, structural, MEP, Title 24, and the site and drainage plan in "
             "one contract."),
            ("We design and permit. We do not build.", "We can connect you with builders in your area and give "
             "them a bid package to price from the same set."),
        ],
        proof=("""    <div class="split" style="margin-top:32px">
      <figure class="proof-fig">
        <img src="images/projects/palisades-ca-house-1800.jpg" alt="Rendering of a two-story cottage-style house with a white picket fence" loading="lazy"/>
        <figcaption>A 1,800 sq ft Palisades fire rebuild we designed (rendering).</figcaption>
      </figure>
      <div class="split-text">
        <span class="eyebrow">What you get</span>
        <h2>A stamped set you can submit.</h2>
        <p class="lead">Your set comes stamped by a California licensed architect, with the structural sheets stamped by a California licensed structural engineer when the city or county requires it. When the reviewers send comments, your architect answers within 3 business days until the permit issues.</p>
      </div>
    </div>"""),
    ),
    value=dict(
        eyebrow="Price and speed",
        h2="Rebuild permit sets from 8 business days, priced by size.",
        intro=("Homes from 1,500 to 4,000 sq ft are priced by size and location, below. Fees follow local market "
               "rates, so your free rundown gives the fee for your property. Smaller and larger homes are priced "
               "in the rundown too. Business days, counted from the day we start. " + PAY_TERMS),
        body='    <div class="groups">\n      %s\n    </div>' % group("New home or duplex").replace(
            '<div class="group">', '<div class="group group-wide">', 1),
        cards=[
            ("Your set from 8 business days.", "Your permit-ready set can be done from 8 business days after we start. Larger homes take longer."),
            ("One contract covers it.", "Architecture, structural, MEP, Title 24, and the site plan come in one fee range."),
            ("We check the path first.", "We check the like-for-like path before you pay, so you do not draw a house that "
             "needs a hearing you did not plan for."),
        ],
        after="    " + ADDONS,
    ),
    middle=[SET_SECTION, HOW_SECTION_HOMES],
    faq_h2="What owners ask about rebuilding.",
    faq=[
        new_faq("Can I add space and still rebuild like-for-like?",
                "Sometimes. Each city and the County set their own limits, and adding space or moving the house "
                "can change your path. We check your parcel and tell you in our first email what fits the "
                "like-for-like path and what a bigger house would take. The city or county makes the final call."),
        new_faq("Do you help with insurance?",
                "No. We do not give insurance or legal advice. We design, engineer, and permit your home, and we "
                "can share the drawings and our schedule with whoever you work with."),
        faq("Do I need a survey before I contact you?"),
        new_faq("Does the timeline include the city's review?",
                "No. You get a submittable set from 8 business days after we start, and larger homes take longer. "
                "Then the city or county reviews it. We answer their comments within 3 business days until the "
                "permit issues."),
        faq("What if my project turns out not to be simple?"),
        faq("Do you build it, or find me a contractor?"),
    ],
    form=dict(
        h2="Your rebuild price and path to permit, by email.",
        intro=("Tell us about the lot and the home you want to rebuild. We research your parcel and the rebuild "
               "rules that cover it, and <b>Richman, our founding architect, emails you personally</b> with our "
               "price, the city's fees, a construction ballpark, and every approval you need, in order."),
        hint=("Under \"What are you building?\", pick \"New home or duplex\", then \"Fire rebuild\". If you need "
              "to show progress by a date, put the date under \"Anything else we should know?\""),
    ),
))

# 3c. Stalled permits
PAGES.append(dict(
    slug="stalled-permit",
    title="Restart a stalled permit. Velocity Studio, California.",
    description=("Permit stuck in plan check with another designer? We take over stalled permit sets anywhere in "
                 "California. " + STALLED_CLAIM.split(", and then")[0] + "."),
    nav=[("problem", "Sound familiar"), ("solution", "How we restart it"), ("pricing", "What it is worth"),
         ("how", "How it works"), ("answers", "Answers")],
    hero=dict(
        h1="Permit stalled? <em>We pick it up.</em>",
        stops_label="How a restart goes, in order",
        cap=STALLED_CLAIM,
        sub="Stamped by a California licensed architect. Structural, MEP, and Title 24 included.",
        cta="Send us your stalled project",
    ),
    stops=[("Send what you have", "Plans, the city's comments, survey, reports"),
           ("Usually 3 to 5 business days", "to pick up the open round, depending on how complete the set is"),
           ("Then to the finish line", "We stay on it until the permit issues")],
    problem=dict(
        eyebrow="Sound familiar?",
        h2="Your designer went quiet, and the city is waiting on you.",
        lead=('<p class="lead">The set went in. The comments came back. Then each round took weeks, or your '
              'designer stopped answering, and now nobody is sure what is left to fix.</p>'),
        cards=[
            ("If it is your home", [
                "<b>Months lost.</b> We have been in plan check for months, and every round takes weeks.",
                "<b>No answers.</b> Our architect stopped replying. We do not know what the city still wants.",
                "<b>Money already spent.</b> We paid for the survey, the soils report, and the plans. I do not want to start over.",
            ]),
            ("If you build or develop", [
                "<b>Carry.</b> I am paying a loan, taxes, and insurance on a lot I cannot build on yet.",
                "<b>Crews.</b> My framer cannot hold a start date for a permit that keeps slipping.",
                "<b>The next project.</b> My money and my attention are stuck in this one.",
            ]),
        ],
    ),
    solution=dict(
        eyebrow="How we restart it",
        h2="We take over the set, redraw it, and work through the open comments.",
        lead=("We take over permit sets that stalled in plan check or were never finished. Send us your plans, "
              "the city's plan check comments, and the survey and reports you already have. We redraw the set "
              "and work through the city's comments so it is ready to resubmit."),
        bullets=[
            ("You keep what you paid for.", "Your survey and reports can usually be reused if they still fit the project. If they are already done, we can "
             "start as soon as the agreement is signed and the deposit is paid."),
            ("The open round, picked up.", STALLED_CLAIM),
            ("One model behind every sheet.", "We rebuild your set in our own 3D model, so a change on one sheet "
             "carries to the plans, elevations, sections, structural, and MEP at once."),
            ("Every discipline in one place.", "Architecture, structural, MEP, and Title 24 under one contract, so "
             "a structural comment does not wait on a separate firm."),
            ("Someone who answers.", "One production architect works on your project and emails you every "
             "business day until it is out the door."),
        ],
    ),
    value=dict(
        eyebrow="What a restart is worth",
        h2="Every month a permit sits stalled costs you.",
        intro=("A stalled permit means another month of loan payments, rent you are not collecting, or a family "
               "still waiting for the space. Stalled permits vary in how complete they are, so we price each "
               "restart after we read your plans and the city's comments. Your free rundown gives the fee and the "
               "timing for your project. Fees follow local market rates."),
        body="",
        cards=[
            ("We usually pick up the open round in 3 to 5 business days.", "Counted from the day we start. "
             "Stalled permits vary in how complete they are."),
            ("You usually do not start over.", "Your survey, soils report, and other reports can usually be reused "
             "if they still fit the project. We tell you after we read your plans."),
            ("We stay to the finish line.", "We stay on each later round of comments until the permit issues. We cannot "
             "promise how long the city takes to review."),
        ],
        after=("""    <div class="paper" style="margin-top:28px;color:var(--dark)">
      <div class="paper-head">
        <span class="paper-title">What to send us</span>
        <span class="paper-meta">Restart checklist</span>
      </div>
      <ol class="index" style="padding-right:0">
        <li><i>1</i><span>The plans or permit set that went to the city</span></li>
        <li><i>2</i><span>The city's plan check comments, every round you have</span></li>
        <li><i>3</i><span>Survey, soils report, arborist report, if you have them</span></li>
        <li><i>4</i><span>Your permit or application number</span></li>
      </ol>
      <div class="paper-foot" style="padding-right:0">
        <div class="stamp-line"><span class="seal">✓</span> Missing something? Send what you have. We tell you what else the city needs.</div>
      </div>
    </div>"""),
    ),
    middle=["""
<!-- ══════════════════════════════════════ 5. HOW A RESTART WORKS ══ -->
<section class="sec" id="how">
  <div class="container">
    <div class="sec-hd">
      <span class="eyebrow">How it works</span>
      <h2>From stalled to resubmitted.</h2>
    </div>
    <div class="journey">
      <div class="stop">
        <div class="stop-img"><video class="clip" src="images/home/journey-1-inputs.mp4" poster="images/home/journey-1-inputs.jpg" muted loop playsinline preload="none" aria-label="A survey, a soils report, and a phone room scan laid out on a kitchen table"></video></div>
        <div class="stop-num">1</div>
        <div class="stop-when">The day you contact us</div>
        <h3>Send what you have</h3>
        <p>Fill in the form below, then reply to Richman's email with your plans, the city's comments, and any survey or reports.</p>
      </div>
      <div class="stop">
        <div class="stop-img"><video class="clip" src="images/home/journey-2-sketch.mp4" poster="images/home/journey-2-sketch.jpg" muted loop playsinline preload="none" aria-label="An architect sketching a floor plan beside a parcel map while on a call with the homeowner"></video></div>
        <div class="stop-num">2</div>
        <div class="stop-when">Usually within one business day</div>
        <h3>Your fee and timing</h3>
        <p>Richman reads the comments and emails you the fee and the timing for your project, and what else the city needs, if anything.</p>
      </div>
      <div class="stop">
        <div class="stop-img"><video class="clip" src="images/home/journey-3-locked.mp4" poster="images/home/journey-3-locked.jpg" muted loop playsinline preload="none" aria-label="A monitor filling with drawing sheets beside a structural engineer's desk"></video></div>
        <div class="stop-num">3</div>
        <div class="stop-when">After the deposit</div>
        <h3>Redraw and pick up the open round</h3>
        <p>We redraw what is needed and pick up the open round of plan check comments, usually in 3 to 5 business days. Stalled permits vary in how complete they are.</p>
      </div>
      <div class="stop">
        <div class="stop-img"><video class="clip" src="images/home/journey-4-delivered.mp4" poster="images/home/journey-4-delivered.jpg" muted loop playsinline preload="none" aria-label="A stamped drawing set with a received stamp and a USB drive being packed"></video></div>
        <div class="stop-num">4</div>
        <div class="stop-when">Until the permit issues</div>
        <h3>Resubmit and follow through</h3>
        <p>You get the stamped set ready to resubmit. We stay on each later round of comments until the permit issues. We can also file it and manage the city portal for you, as an add-on.</p>
      </div>
    </div>
  </div>
</section>
"""],
    faq_h2="What people ask about restarting a permit.",
    faq=[
        faq("Can you take over a permit that stalled with someone else?"),
        new_faq("Do I have to start over?",
                "Usually not. Your survey and reports can be reused if they still fit the project, and we build on "
                "the work already done where we "
                "can. We tell you what has to be redrawn after we read your plans and the city's comments."),
        new_faq("What does a restart cost?",
                "Stalled permits vary in how complete they are, so we price each restart after reading your plans "
                "and comments. Your free rundown gives the fee and the timing for your project. Fees follow local "
                "market rates."),
        new_faq("How long until I have the permit?",
                "We cannot promise that, because the city reviews on its own schedule. What we control is our "
                "side: we can usually pick up the open round of comments in 3 to 5 business days, and we stay on "
                "each later round until the permit issues."),
        faq("Do you build it, or find me a contractor?"),
    ],
    form=dict(
        h2="Your restart fee and timing, by email.",
        intro=("Tell us about the property and where the permit stands. <b>Richman, our founding architect, emails "
               "you personally</b> with our fee, the timing for your project, and what the city still needs."),
        hint=("In the form, answer \"Yes, it stalled or needs a new designer\" to \"Has this project been to the "
              "city already?\", and check the documents you have, including the city's plan check comments."),
    ),
))

# 3d. New homes and whole-house builds
PAGES.append(dict(
    slug="new-home",
    title="New home permit sets from 8 business days. Velocity Studio, California.",
    description=("Stamped, permit-ready drawings for new homes, teardown rebuilds, large additions, and duplexes "
                 "to fourplexes anywhere in California. Homes from 8 business days and $13K, fourplexes from 15. "
                 "Fees follow local market rates."),
    nav=[("problem", "Sound familiar"), ("solution", "How we do it"), ("pricing", "Price and speed"),
         ("how", "How it works"), ("answers", "Answers")],
    hero=dict(
        h1="Your new home, <em>permit-ready in days.</em>",
        stops_label="Project range, largest to smallest",
        cap=("New homes, teardowns, large additions and second stories, and duplexes to fourplexes. Priced by "
             "size and location."),
        sub="Stamped by a California licensed architect. Structural, MEP, and Title 24 included.",
        cta="Get your price and permit path",
    ),
    stops=[("8,000 sq ft fourplex", "From 15 business days · $26K to $41K"),
           ("4,000 sq ft house", "From 10 business days · $17K to $27K"),
           ("2,000 sq ft house", "From 8 business days · $13K to $20K")],
    problem=dict(
        eyebrow="Sound familiar?",
        h2="Drawings for a house should not take months.",
        lead=('<p class="lead">Owners and builders tell us the same story. They compare a few architects, the '
              'quotes are high, the schedules are long, and architecture, structural, and energy work come as '
              'three bills from three firms.</p>'
              '<p class="lead" style="margin-bottom:0">What that costs depends on who you are.</p>'),
        cards=[
            ("If it is your home", [
                "<b>Time.</b> Every architect we talked to quoted months, and that was before the city.",
                "<b>Price creep.</b> I do not want the fee to go up after we sign.",
                "<b>Taste.</b> I want it to feel like a custom home, not a stock plan.",
            ]),
            ("If you build or develop", [
                "<b>Carry.</b> Every month between closing and permit is a loan payment, taxes, and insurance on land that earns nothing.",
                "<b>Crews.</b> Your framer and your subs cannot hold a start date for a permit that keeps slipping.",
                "<b>Your next project.</b> You cannot buy the next lot while your capital is stuck in this one.",
            ]),
        ],
    ),
    solution=dict(
        eyebrow="How we do it",
        h2="A custom home from a kit of parts, ready to submit from 8 business days.",
        lead=("The layout has to change with your program and your site. Everything else is already in our "
              "library, so nothing on your project is drawn from scratch twice."),
        bullets=[
            ("Your design, not a template.", "Bring a plan you bought, a house you like, a sketch, or nothing. We "
             "sketch it with you on the first call."),
            ("A kit of parts, not a blank sheet.", "Walls, roofs, stairs, kitchens, baths, details, and structure "
             "are drawn and engineered once, then fitted to your layout."),
            ("One 3D model drives every sheet.", "A change to the layout flows to plans, elevations, sections, "
             "structural, and MEP at once."),
            ("One contract for all of it.", "Architecture, structural, MEP, and Title 24, with one production "
             "architect on your project from start to delivery."),
            ("Repeat sets for builders.", "The same plan on a new lot from 5 business days, priced per set."),
        ],
        proof=('    <p class="lead" style="margin-top:28px;color:var(--muted)">Drawing for permit in California '
               'since 2025, from a 1,800 sq ft fire rebuild in the Palisades to a six-story mixed-use building in '
               'Los Altos.</p>'),
    ),
    value=dict(
        eyebrow="Price and speed",
        h2="New home permit sets from $13K, ready to submit from 8 business days.",
        intro=("Homes to 4,000 sq ft and large additions are priced by size and location, below. Fees follow "
               "local market rates, so your free rundown gives the fee for your property. Duplexes to fourplexes "
               "are quoted in writing. Business days, counted from the day we start. " + PAY_TERMS),
        body='    <div class="groups">\n      %s\n      %s\n      %s\n    </div>' % (
            group("New home or duplex"),
            '<div class="group">\n        <header><h3>Addition</h3><span class="grange">existing house · from 9 business days</span></header>\n        '
            + grow("Large addition")
            + '\n        <div class="gfoot">Scope is confirmed in writing, before you pay.</div>\n      </div>',
            group("Duplex to fourplex, and more than one building")),
        cards=[
            ("Your set from 8 business days.", "Your permit-ready set can be done from 8 business days after we start. Larger homes take longer."),
            ("One contract covers it.", "Architecture, structural, MEP, and Title 24 come in one fee range, not from three firms."),
            ("Less waiting on drawings.", "For builders and developers, the drawing part of the wait starts at 8 "
             "business days. The city's review is separate, so what you save depends on where your time goes today."),
        ],
        after="    " + ADDONS,
    ),
    middle=[SET_SECTION, HOW_SECTION],
    faq_h2="What people ask before they start.",
    faq=[
        faq("Is the price the whole price?"),
        faq("Do I need a survey before I contact you?"),
        faq("Do I have to pick from your designs?"),
        faq("Can I change things?"),
        faq("What if my project turns out not to be simple?"),
        faq("Do you build it, or find me a contractor?"),
    ],
    form=dict(
        h2="Your price and path to permit, by email.",
        intro=("Tell us about the lot and the home you want to build. We research your parcel and your city's "
               "rules, and <b>Richman, our founding architect, emails you personally</b> with our price, the "
               "city's fees, a construction ballpark, and every approval you need, in order."),
        hint=("Building more than one unit, or the same plan on several lots? Say so under \"Anything else we "
              "should know?\" and we will quote it in writing."),
    ),
))


def main():
    for p in PAGES:
        out = page(p)
        dest = ROOT / (p["slug"] + ".html")
        dest.write_bytes(out.encode("utf-8"))
        print("wrote", dest.name, len(out), "bytes")


if __name__ == "__main__":
    main()
