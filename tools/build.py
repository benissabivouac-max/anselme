#!/usr/bin/env python3
"""
Generate the site's HTML from data/menu.json + data/strings.json.

    python3 tools/build.py

Writes index.html, index-fr.html, menu.html and menu-fr.html. Never edit those
four files by hand — they are overwritten. Change the data files instead.

Responsive image variants are produced separately by tools/images.py.
"""

import html
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MENU_SIZES = "(min-width: 960px) 124px, (min-width: 640px) 108px, 92px"
WAY_SIZES = "(min-width: 900px) 380px, (min-width: 640px) 45vw, 84px"
PICK_SIZES = "58px"
HERO_SIZES = "100vw"

THUMB_WIDTHS = [200, 390]
HERO_WIDTHS = [640, 900, 1170]


def e(text):
    """Escape text for HTML, leaving intentional <br> markup alone."""
    return html.escape(str(text), quote=False).replace("&lt;br&gt;", "<br>")


def money(value, lang):
    """$13.00 in English, 13,00 $ in French — Quebec convention."""
    if value is None:
        return ""
    if lang == "fr":
        # thousands separated by a space, comma as the decimal mark, and a
        # non-breaking space before the sign so it never wraps alone
        body = f"{value:,.2f}".replace(",", " ").replace(".", ",")
        return f"{body} $"
    return f"${value:,.2f}"


def picture(src, widths, sizes, alt, css_class, *, lazy=True, extra=""):
    """<picture> with a WebP source and a JPEG srcset fallback."""
    base, _ = os.path.splitext(src)
    jpg = ", ".join(f"{base}-{w}.jpg {w}w" for w in widths)
    webp = ", ".join(f"{base}-{w}.webp {w}w" for w in widths)
    loading = 'loading="lazy" decoding="async"' if lazy else 'fetchpriority="high" decoding="async"'
    return (
        f'<picture><source type="image/webp" srcset="{webp}" sizes="{sizes}">'
        f'<img src="{src}" alt="{html.escape(alt, quote=True)}" class="{css_class}" '
        f'{loading} srcset="{jpg}" sizes="{sizes}"{extra}></picture>'
    )


# --------------------------------------------------------------------------
# menu page
# --------------------------------------------------------------------------

def render_item(item, lang):
    name = e(item["name"][lang])
    desc = item.get("desc")
    desc_html = f'\n          <p class="item-desc">{e(desc[lang])}</p>' if desc else ""
    price = money(item.get("price"), lang)
    price_html = f'\n          <p class="item-price">{price}</p>' if price else ""

    if item.get("image"):
        media = picture(item["image"], THUMB_WIDTHS, MENU_SIZES,
                        item["name"][lang], "item-img")
        body_class = "item-body"
    elif item.get("photoMissing"):
        media = '<div class="item-img item-img-placeholder" aria-hidden="true"></div>'
        body_class = "item-body"
    else:
        media = ""
        body_class = "item-body item-body-full"

    media_html = f"\n        {media}" if media else ""
    return (
        f'      <div class="item">{media_html}\n'
        f'        <div class="{body_class}">\n'
        f'          <h3>{name}</h3>{desc_html}{price_html}\n'
        f'        </div>\n'
        f'      </div>'
    )


def render_category(cat, lang):
    rows = []
    for i, item in enumerate(cat["items"]):
        if i:
            rows.append('      <hr class="hr item-divider">')
        rows.append(render_item(item, lang))
    body = "\n\n".join(rows)
    return (
        f'    <section class="menu-category" id="{cat["id"]}">\n'
        f'      <h2>{e(cat["name"][lang])}</h2>\n\n{body}\n'
        f'    </section>'
    )


def build_menu(menu, strings, lang):
    t = strings[lang]
    other = "fr" if lang == "en" else "en"
    home = "index.html" if lang == "en" else "index-fr.html"
    swap = "menu-fr.html" if lang == "en" else "menu.html"
    address = strings["addressFr"] if lang == "fr" else strings["site"]["address"]

    tabs = "\n".join(
        f'        <button class="tab{" active" if i == 0 else ""}" '
        f'data-target="{c["id"]}">{e(c["name"][lang])}</button>'
        for i, c in enumerate(menu["categories"])
    )
    categories = "\n\n".join(render_category(c, lang) for c in menu["categories"])
    hero = picture("img/hero.jpg", HERO_WIDTHS, HERO_SIZES, "", "hero-img",
                   lazy=False, extra=' width="1170" height="346"')

    return f"""<!DOCTYPE html>
<html lang="{t['lang']}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(t['menuTitle'])}</title>
<meta name="description" content="{html.escape(t['menuDesc'], quote=True)}">
<link rel="alternate" hreflang="{other}" href="{swap}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,400..900&family=Figtree:wght@300..800&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/style.css">
</head>
<body>

<!-- Generated by tools/build.py from data/menu.json — do not edit by hand -->

<div class="side-menu-overlay" id="sideMenuOverlay"></div>
<nav class="side-menu" id="sideMenu">
  <button class="side-menu-close" id="sideMenuClose" aria-label="{e(t['closeMenu'])}">&times;</button>

  <button class="btn-signin">{e(t['signIn'])}</button>

  <ul class="side-menu-links">
    <li>
      <a href="{home}">
        <span class="icon icon-home" aria-hidden="true"></span>
        {e(t['home'])}
      </a>
    </li>
    <li>
      <a href="#register">
        <span class="icon icon-register" aria-hidden="true"></span>
        {e(t['register'])}
      </a>
    </li>
  </ul>

  <div class="side-menu-divider"></div>

  <ul class="side-menu-links">
    <li>
      <a href="{swap}" hreflang="{other}">
        <span class="icon icon-globe" aria-hidden="true"></span>
        {e(t['langSwitchLabel'])}
      </a>
    </li>
  </ul>

  <div class="powered-by">{e(strings['site']['poweredBy'])} <span class="powered-by-b">B</span><span class="powered-by-r">R</span></div>
</nav>

<header class="topbar" id="top">
  <button class="burger" id="burgerBtn" aria-label="{e(t['menuAria'])}">
    <span></span><span></span><span></span>
  </button>
  <a class="topbar-lang" href="{swap}" hreflang="{other}">{e(t['langSwitchLabel'])}</a>
</header>

<main>

  <section class="hero">
    {hero}
    <div class="hero-overlay">
      <img src="img/logo-badge.png" alt="" class="hero-logo" width="200" height="200">
      <p class="hero-name">{e(strings['site']['brand'])}</p>
    </div>
  </section>

  <div class="order-toggle">
    <button class="order-toggle-btn active">{e(t['delivery'])}</button>
    <button class="order-toggle-btn">{e(t['pickup'])}</button>
  </div>

  <p class="status-closed">{e(t['closed'])}</p>
  <p class="status-opens">{e(t['opens'])}</p>
  <p class="address">{e(address)} &nbsp;&bull;&nbsp; <a href="#more-info" class="more-info-link">{e(t['moreInfo'])}</a></p>

  <hr class="hr">

  <div class="menu-shell">

    <div class="menunav" id="menunav">
      <div class="search-wrap">
        <input type="text" class="search-input" placeholder="{html.escape(t['searchPlaceholder'], quote=True)}">
        <span class="icon icon-search" aria-hidden="true"></span>
      </div>

      <p class="menunav-label">{e(t['categories'])}</p>

      <nav class="tabs" id="tabs" aria-label="{html.escape(t['categoriesAria'], quote=True)}">
{tabs}
      </nav>
    </div>

    <div class="menu">

{categories}

    </div><!-- /.menu -->
  </div><!-- /.menu-shell -->

</main>

<script src="js/main.js"></script>
</body>
</html>
"""


# --------------------------------------------------------------------------
# landing page
# --------------------------------------------------------------------------

def find_item(menu, cat_id, index):
    for c in menu["categories"]:
        if c["id"] == cat_id:
            return c["items"][index]
    raise KeyError(cat_id)


PICK_REFS = [
    ("kapsalon-menu", 1),
    ("kap-burgers", 1),
    ("kap-desserts", 0),
    ("milkshakes", 1),
]

WAY_IMAGES = [
    "img/menu/kapsalon-large.jpg",
    "img/menu/big-boss.jpg",
    "img/menu/waffle-spicy-cocktail.jpg",
    "img/menu/caesar-salad.jpg",
    "img/menu/milkshake-oreo.jpg",
]


def build_home(menu, strings, lang):
    t = strings[lang]
    other = "fr" if lang == "en" else "en"
    menu_page = "menu.html" if lang == "en" else "menu-fr.html"
    swap = "index-fr.html" if lang == "en" else "index.html"
    address = strings["addressFr"] if lang == "fr" else strings["site"]["address"]

    layers = "\n".join(
        f'          <li class="layer" data-layer="{i + 1}">\n'
        f'            <span class="layer-rule" aria-hidden="true"></span>\n'
        f'            <span class="layer-name">{e(l["name"])}</span>\n'
        f'            <span class="layer-note">{e(l["note"])}</span>\n'
        f'          </li>'
        for i, l in enumerate(t["layers"])
    )

    ways = "\n".join(
        f'        <li class="way">\n'
        f'          {picture(WAY_IMAGES[i], THUMB_WIDTHS, WAY_SIZES, w["name"], "")}\n'
        f'          <div class="way-body">\n'
        f'            <h3 class="way-name">{e(w["name"])}</h3>\n'
        f'            <p class="way-note">{e(w["note"])}</p>\n'
        f'          </div>\n'
        f'        </li>'
        for i, w in enumerate(t["ways"])
    )

    picks = []
    for i, (cat_id, idx) in enumerate(PICK_REFS):
        item = find_item(menu, cat_id, idx)
        picks.append(
            f'        <li class="pick">\n'
            f'          {picture(item["image"], THUMB_WIDTHS, PICK_SIZES, "", "")}\n'
            f'          <span class="pick-name">{e(item["name"][lang])}</span>\n'
            f'          <span class="pick-note">{e(t["picksNotes"][i])}</span>\n'
            f'          <span class="pick-price">{money(item["price"], lang)}</span>\n'
            f'        </li>'
        )
    picks_html = "\n".join(picks)

    hero = picture("img/hero.jpg", HERO_WIDTHS, HERO_SIZES, "", "hero-media-el",
                   lazy=False, extra=' width="1170" height="346"')

    menu_summary = t["ticketMenuValue"].format(
        categories=len(menu["categories"]),
        items=sum(len(c["items"]) for c in menu["categories"]),
    )

    return f"""<!DOCTYPE html>
<html lang="{t['lang']}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(t['homeTitle'])}</title>
<meta name="description" content="{html.escape(t['homeDesc'], quote=True)}">
<link rel="alternate" hreflang="{other}" href="{swap}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,400..900&family=Figtree:wght@300..800&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/landing.css">
</head>
<body>

<!-- Generated by tools/build.py from data/strings.json — do not edit by hand -->

<a class="skip-link" href="#main">{e(t['skipToContent'])}</a>

<header class="siteheader" id="siteheader">
  <a class="brandmark" href="{'index.html' if lang == 'en' else 'index-fr.html'}">
    <img src="img/logo-badge.png" alt="" width="200" height="200" class="brandmark-badge">
    <span class="brandmark-text">{e(strings['site']['brand'])}</span>
  </a>
  <div class="header-actions">
    <a class="langlink" href="{swap}" hreflang="{other}">{e(t['langSwitchLabel'])}</a>
    <a class="btn btn-order btn-sm" href="{menu_page}">{e(t['order'])}</a>
  </div>
</header>

<main id="main">

  <section class="hero">
    <div class="hero-media">
      <!--
        PHOTOGRAPHER ASSET SLOT
        When the video is ready, replace the <picture> below with:

        <video class="hero-media-el" autoplay muted loop playsinline
               poster="img/hero.jpg">
          <source src="video/hero.webm" type="video/webm">
          <source src="video/hero.mp4"  type="video/mp4">
        </video>

        Keep it under ~5 MB, 5-10s, no audio.
      -->
      {hero}
      <div class="hero-scrim" aria-hidden="true"></div>
    </div>

    <div class="hero-inner">
      <img src="img/logo-badge.png" alt="" width="200" height="200" class="hero-badge">
      <p class="kicker kicker-onphoto">{e(t['heroKicker'])}</p>
      <h1 class="hero-title">{e(strings['site']['brand'])}</h1>
      <p class="hero-lede">{e(t['heroLede'])}</p>
      <div class="hero-actions">
        <a class="btn btn-order" href="{menu_page}">{e(t['orderNow'])}</a>
        <a class="btn btn-ghost" href="#build">{e(t['whatIsIt'])}</a>
      </div>
      <p class="hero-meta">
        <span>{e(address)}</span>
        <a class="hero-lang" href="{swap}" hreflang="{other}">{e(t['langSwitchLabel'])}</a>
      </p>
    </div>
  </section>

  <section class="band band-paper" id="build">
    <div class="wrap build-grid">

      <div class="build-copy">
        <p class="kicker">{e(t['buildKicker'])}</p>
        <h2 class="h2">{e(t['buildTitle'])}</h2>
        <p class="lede">{e(t['buildLede'])}</p>
        <a class="btn btn-order" href="{menu_page}#kapsalon-menu">{e(t['buildCta'])}</a>
      </div>

      <div class="tray" id="tray">
        <div class="tray-rim" aria-hidden="true"></div>
        <ol class="layers">
{layers}
        </ol>
        <p class="tray-caption">{e(t['trayCaption'])}</p>
      </div>

    </div>
  </section>

  <section class="band band-ink" id="freestyle">
    <div class="wrap">
      <p class="kicker">{e(t['freestyleKicker'])}</p>
      <h2 class="h2">{e(t['freestyleTitle'])}</h2>
      <p class="lede">{e(t['freestyleLede'])}</p>

      <ul class="ways">
{ways}
      </ul>
    </div>
  </section>

  <section class="band band-yellow" id="picks">
    <div class="wrap">
      <p class="kicker">{e(t['picksKicker'])}</p>
      <h2 class="h2">{e(t['picksTitle'])}</h2>

      <ul class="picks">
{picks_html}
      </ul>

      <a class="btn btn-ink" href="{menu_page}">{e(t['picksCta'])}</a>
    </div>
  </section>

  <section class="band band-paper" id="find">
    <div class="wrap find-grid">
      <div>
        <p class="kicker">{e(t['findKicker'])}</p>
        <h2 class="h2 h2-address">{e(address).replace(', ', ',<br>')}</h2>
        <div class="find-actions">
          <a class="btn btn-order" href="{menu_page}">{e(t['findCta'])}</a>
        </div>
      </div>

      <div class="ticket">
        <p class="ticket-head">{e(t['ticketHead'])}</p>
        <dl class="ticket-rows">
          <div class="ticket-row"><dt>{e(t['ticketAddress'])}</dt><dd>{e(address)}</dd></div>
          <div class="ticket-row"><dt>{e(t['ticketOrdering'])}</dt><dd>{e(t['ticketOrderingValue'])}</dd></div>
          <div class="ticket-row"><dt>{e(t['ticketMenu'])}</dt><dd>{e(menu_summary)}</dd></div>
        </dl>
        <p class="ticket-foot">{e(t['ticketFoot'])}</p>
      </div>
    </div>
  </section>

</main>

<footer class="sitefooter">
  <div class="wrap footer-inner">
    <img src="img/logo-badge.png" alt="" width="200" height="200" class="footer-badge">
    <p class="footer-name">{e(t['footerName'])}</p>
    <nav class="footer-nav">
      <a href="{menu_page}">{e(t['footerMenu'])}</a>
      <a href="#build">{e(t['footerBuild'])}</a>
      <a href="#find">{e(t['footerFind'])}</a>
      <a href="{swap}" hreflang="{other}">{e(t['langSwitchLabel'])}</a>
    </nav>
  </div>
</footer>

<script src="js/landing.js"></script>
</body>
</html>
"""


def main():
    with open(os.path.join(ROOT, "data", "menu.json"), encoding="utf-8") as f:
        menu = json.load(f)
    with open(os.path.join(ROOT, "data", "strings.json"), encoding="utf-8") as f:
        strings = json.load(f)

    outputs = {
        "menu.html": build_menu(menu, strings, "en"),
        "menu-fr.html": build_menu(menu, strings, "fr"),
        "index.html": build_home(menu, strings, "en"),
        "index-fr.html": build_home(menu, strings, "fr"),
    }

    for name, content in outputs.items():
        with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
            f.write(content)
        print(f"wrote {name:16} {len(content) / 1024:6.1f} KB")

    items = sum(len(c["items"]) for c in menu["categories"])
    print(f"\n{len(menu['categories'])} categories, {items} items, 2 languages")

    estimated = [
        f'{i["name"]["en"]} ({money(i["price"], "en")})'
        for c in menu["categories"] for i in c["items"] if i.get("priceEstimated")
    ]
    if estimated:
        print("\nprices still estimated, not confirmed from the live site:")
        for x in estimated:
            print("  -", x)

    missing = [
        i["name"]["en"]
        for c in menu["categories"] for i in c["items"] if i.get("photoMissing")
    ]
    if missing:
        print("\nawaiting photos:")
        for x in missing:
            print("  -", x)


if __name__ == "__main__":
    sys.exit(main())
