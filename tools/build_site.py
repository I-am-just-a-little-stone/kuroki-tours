"""Generate the nationwide Kuroki Tours site from the destination dataset."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

from build_destinations import slugify
from site_blocks import (
    DATA, DESTINATIONS, INTERESTS, JOURNAL, NEWS, REGIONS, TRIP_PLAN,
    esc, img, page, svg_arrow, svg_north_east, svg_pin, svg_star, write,
)
from site_content import INTEREST_PAGES, JOURNAL_PAGES, NEWS_PAGES, PLAN_PAGES, SEASONS

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
BY_NAME = {d["name"]: d for d in DESTINATIONS}
REGION = {r["id"]: r for r in REGIONS}
TAG_LABEL = {
    "temple": "Temples", "shrine": "Shrines", "castle": "Castles", "onsen": "Onsen",
    "food": "Food & drink", "anime": "Manga & anime", "garden": "Gardens",
    "hiking": "Hiking", "shopping": "Shopping", "flowers": "Flowers",
    "nature": "Nature", "city": "City", "culture": "Culture", "history": "History",
}
CAT_LABEL = {"onsen": "Onsen", "nature": "Nature", "culture": "Culture", "food": "Food", "city": "City"}
TAG_INTEREST = {
    "temple": "temples", "shrine": "shrines", "castle": "castles", "onsen": "onsen",
    "food": "food", "anime": "anime", "garden": "gardens", "hiking": "hiking",
    "shopping": "shopping", "flowers": "flowers",
}


def p(text: str, css: str = "") -> str:
    cls = f' class="{css}"' if css else ""
    return f"<p{cls}>{esc(text)}</p>"


def crumbs(items: list[tuple[str, str | None]]) -> str:
    bits = []
    for i, (label, href) in enumerate(items):
        if href:
            bits.append(f'<a href="{href}">{esc(label)}</a>')
        else:
            bits.append(f"<span>{esc(label)}</span>")
        if i < len(items) - 1:
            bits.append('<span aria-hidden="true">/</span>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + "".join(bits) + "</nav>"


def section_head(label: str, title: str, copy: str, side: str = "", actions: str = "") -> str:
    side_html = f'<div class="section-head__side"><span class="eyebrow">{esc(label)}</span><span class="mono">{esc(side)}</span></div>'
    action_html = f'<div class="section-head__actions">{actions}</div>' if actions else ""
    return f"""
      <div class="section-head">
        {side_html}
        <div class="section-head__body">
          <h2>{title}</h2>
          <p>{esc(copy)}</p>
          {action_html}
        </div>
      </div>"""


def dest_href(d: dict) -> str:
    return d["page"] or f"mapa.html?spot={d['slug']}"


def dest_card(d: dict, show_region: bool = False) -> str:
    note = d["blurb"] or f"An atlas entry in {REGION[d['region']]['name']}. Open the map for its exact position and a transport hand-off."
    badge = "Field guide" if d["page"] else "Atlas"
    region = f'<span class="dest-card__region">{esc(REGION[d["region"]]["name"])}</span>' if show_region else ""
    return f"""
        <a class="dest-card" href="{dest_href(d)}" data-reveal>
          <div class="dest-card__media">
            {img(d["cardSlug"], f"{d['name']}, {REGION[d['region']]['name']}", sizes="(max-width: 760px) 50vw, 25vw")}
            <span class="dest-card__badge">{badge}</span>
          </div>
          <div class="dest-card__body">
            {region}
            <h3 class="dest-card__title">{esc(d['name'])}</h3>
            <p class="dest-card__note">{esc(note)}</p>
            <div class="dest-card__foot">
              <span>{esc(", ".join(TAG_LABEL.get(t, t) for t in d['tags'][:2]))}</span>
              {svg_north_east()}
            </div>
          </div>
        </a>"""


def atlas(dests: list[dict], key: str, show_region_filter: bool = False) -> str:
    cats = []
    for d in dests:
        if d["cat"] not in cats:
            cats.append(d["cat"])
    cat_order = [c for c in ("onsen", "nature", "culture", "food", "city") if c in cats]
    chips = ['<button class="atlas-chip is-active" type="button" data-atlas-cat="all" aria-pressed="true">All</button>']
    for cat in cat_order:
        chips.append(
            f'<button class="atlas-chip" type="button" data-atlas-cat="{cat}" aria-pressed="false">{CAT_LABEL[cat]}</button>'
        )
    region_select = ""
    if show_region_filter:
        options = ['<option value="all">All nine regions</option>'] + [
            f'<option value="{r["id"]}">{esc(r["name"])} ({r["count"]})</option>' for r in REGIONS
        ]
        region_select = f'<select class="atlas-select" data-atlas-region-select aria-label="Filter by region">{"".join(options)}</select>'
    rows = []
    for index, d in enumerate(dests, 1):
        label = "Field guide" if d["page"] else "Atlas entry"
        rows.append(f"""
          <a class="atlas-row" href="{dest_href(d)}" data-name="{esc(d['name'].lower())}" data-region="{d['region']}" data-cat="{d['cat']}" data-tags="{esc(' '.join(d['tags']))}">
            <span class="atlas-row__idx">{index:03d}</span>
            <span class="atlas-row__main">
              <strong>{esc(d['name'])}</strong>
              <span>{esc(" · ".join(TAG_LABEL.get(t, t) for t in d['tags'][:3]))}</span>
            </span>
            <span class="atlas-row__region">{esc(REGION[d['region']]['name'])}</span>
            <span class="atlas-row__type">{label}</span>
            <span class="atlas-row__go" aria-hidden="true">{svg_north_east()}</span>
          </a>""")
    return f"""
      <div class="atlas" data-atlas data-atlas-key="{key}" data-atlas-region="{key if key in REGION else 'all'}">
        <div class="atlas-toolbar">
          <label class="atlas-search">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
            <input type="search" placeholder="Search {len(dests)} places…" aria-label="Search destinations" data-atlas-search>
          </label>
          {region_select}
          <div class="atlas-chips" role="group" aria-label="Filter by category">{''.join(chips)}</div>
          <span class="atlas-count" data-atlas-count data-total="{len(dests)}">{len(dests)} places</span>
        </div>
        <div class="atlas-list" data-atlas-list>
          {''.join(rows)}
          <p class="atlas-empty" data-atlas-empty hidden>No places match that search. Try a broader term, or reset the filters.</p>
        </div>
        <p class="atlas-note">Distance and positions are approximate. Field guides are full editorial pages; atlas entries open the interactive map.</p>
      </div>"""


DEST_COPY = {
    "onsen": {
        "second": "{name} belongs to the older idea of a Japanese holiday: arrive before check-in, walk the street in yukata, take one bath before dinner and another before bed. The water is the point, but the ritual around it is what makes the stay.",
        "quote": "The bath is not an activity. It is the reason the day has an edge.",
        "morning": "Walk the town before breakfast, when the steam is still rising and the shopkeepers are hosing down the pavement. Save the second bath for after the coffee.",
        "afternoon": "Keep the afternoon deliberately small: one garden, one lunch, one nap. You are here to do less, and the town is built for it.",
        "evening": "Bath, dinner, bath. If the ryokan serves dinner in your room, take it. If there is a public bath, go after 9pm when the day visitors have gone.",
    },
    "nature": {
        "second": "{name} is a landscape that sets its own terms. Weather can close a road, a trail or a view without warning, so the day works best in layers: an early start, a flexible middle and a warm place to land. The reward is the kind of quiet you do not find in the cities.",
        "quote": "The mountain does not owe you a view. The walk is still worth it.",
        "morning": "Be at the trailhead or the viewpoint early. In {name}, the first hour has the best light, the fewest people and the most reliable weather window.",
        "afternoon": "Leave the afternoon loose. If the weather holds, add the second walk; if it turns, retreat to a visitor centre, an onsen or a long lunch.",
        "evening": "Find the sunset side of the valley, then eat early. Rural kitchens close sooner than city ones, and the drive back is part of the day.",
    },
    "culture": {
        "second": "{name} rewards one thing properly rather than five things quickly. Arrive at opening, sit with the main building for longer than feels efficient, then walk the side lanes. The detail is in the joinery, the moss and the way the path was designed to reveal the view.",
        "quote": "Go at opening. The same place at noon is a different, louder building.",
        "morning": "Arrive at opening and go straight to the main hall or keep while it is still quiet. Leave the shop and the tea house for later.",
        "afternoon": "Walk the lesser path. In {name}, the smaller halls, gardens and lanes are usually where the day becomes memorable.",
        "evening": "Stay for the last light if the site allows it, then eat nearby rather than rushing back to a city. The area after closing is part of the place.",
    },
    "food": {
        "second": "{name} is best approached through its kitchens. Start with the market or the station counter, take one long lunch, and leave dinner to a place with a short menu and a full room. The point is not to tick off famous restaurants; it is to eat where the city actually eats.",
        "quote": "The best table is rarely the one with the longest queue.",
        "morning": "Start at the market or a standing counter. In {name}, breakfast is often the most honest meal of the day and the cheapest way into the local larder.",
        "afternoon": "Take one long lunch and then walk it off. A food hall, a craft shop and a park are a better afternoon than a second restaurant.",
        "evening": "Book one counter, not three. Ask what is local, order the thing you cannot identify, and finish with a walk rather than a taxi.",
    },
    "city": {
        "second": "{name} works in neighbourhoods, not landmarks. Pick two adjacent areas, walk between them and let the day fill in: a market breakfast, a bookshop, a gallery, a coffee, a very late dinner. The city rewards curiosity more than efficiency.",
        "quote": "A city is not a list. It is a sequence of streets.",
        "morning": "Start in an older neighbourhood before the shops open. In {name}, the first two hours are for walking, not for museums.",
        "afternoon": "Choose one anchor — a gallery, a market, a garden — and let the rest of the afternoon be drift. The best shop is usually on the way to somewhere else.",
        "evening": "Eat late and locally. Pick a counter or an izakaya with a handwritten menu, then take the long way home.",
    },
}

DAY_ITEM = {
    "temple": ("Arrive at opening", "The main hall, the garden, then the subtemples. Sit for ten minutes without taking a photograph."),
    "shrine": ("Approach slowly", "Use the temizuya, bow at the gate, and walk to the side of the path. The forest around the shrine is part of the visit."),
    "castle": ("Climb before the groups", "The keep first, the gardens second, the town third. Check whether the interior is original or a reconstruction."),
    "onsen": ("First bath", "Wash thoroughly, rinse, then ease in. Keep the water off your hair and your voice low. The second bath is the one you remember."),
    "food": ("Market breakfast", "Go early, buy one thing you cannot name, and eat it standing up. Save the famous restaurant for another day."),
    "anime": ("Old bookshops", "Start with the second-hand floors, not the newest arcade. Ask before photographing people or shop interiors."),
    "garden": ("One garden, slowly", "Follow the path once without stopping, then sit at the best view for fifteen minutes. The garden is designed for both."),
    "hiking": ("On the trail by 7", "Carry water, layers and cash. Check the last bus or lift time before you set out, not after."),
    "shopping": ("Craft before souvenirs", "Visit one workshop or specialist shop rather than a whole street. Buy one thing you will actually use."),
    "flowers": ("First light", "The bloom is best before the buses. Check the local flowering report, not the national forecast."),
    "nature": ("Weather window", "Take the early forecast seriously. If the mountain is clouded in, choose the lower walk and keep the big one for tomorrow."),
    "city": ("Old neighbourhood", "Walk before the shops open, then find breakfast in a market or a kissaten. No agenda until 11."),
}
DAY_AFTER = {
    "onsen": "Lunch, a short walk, and a nap. If there is a second bathhouse in town, try it. The afternoon is not for sightseeing.",
    "nature": "One more short walk if the weather holds, then a visitor centre or a long indoor lunch. Keep the evening drive short.",
    "culture": "The side hall, the garden and the local museum. Then tea, a shop and the walk back through the old lanes.",
    "food": "One long lunch, then a food hall or a market street. Walk between the two rather than taking the train.",
    "city": "One gallery or museum, one shop, one coffee. Leave a gap for the thing you did not plan.",
    "hiking": "The ridge or the waterfall, then back before the light goes. A hot bath and an early dinner are the correct end.",
    "shopping": "Compare before buying, ask about care and shipping, and keep receipts for tax-free shopping.",
    "temple": "The subtemple garden, a tea, and the cemetery path if there is one. The light is better after 3pm.",
    "shrine": "The outer shrine, the shrine shop and the forest path. Do not rush the approach.",
    "garden": "The second garden or the view from above. A garden changes completely when the light softens.",
    "flowers": "The second field or the greenhouse. Have lunch away from the main car park.",
    "castle": "The town below: a merchant street, a local museum, a coffee with a view of the keep.",
    "anime": "A smaller district, a bookshop, a game centre. Eat somewhere normal, away from the main strip.",
}
DAY_EVENING = {
    "onsen": "Bath, dinner, bath. Sleep early; the morning water is the best one.",
    "nature": "Sunset at the viewpoint, then an early dinner and a short drive back. Do not add a night walk unless it is guided.",
    "culture": "Stay for the last light, then eat in the old quarter rather than returning to the city centre.",
    "food": "One counter, a short menu and a local sake. Ask the server what they would order.",
    "city": "An izakaya or a standing bar, then a walk through a lit-up street. Take the last train without rushing.",
    "hiking": "Soak, eat, sleep. Lay out tomorrow's layers before you sit down to dinner.",
    "shopping": "A quiet dinner and a final look at what you bought. Leave the packing for the morning.",
    "temple": "The gate at dusk, then a simple meal. Kyoto and Nara are at their best after the day visitors leave.",
    "shrine": "The lanterns come on. Walk the approach once more, then find dinner nearby.",
    "garden": "A last turn around the pond, then dinner. Gardens close early; plan around the gate.",
    "flowers": "Sunset in the fields if the site allows it, then a local meal. Do not drive a mountain road in the dark.",
    "castle": "Walk the old town at dusk, then eat somewhere with a local menu and no photographs on the wall.",
    "anime": "An arcade, a late bookshop, a bowl of noodles. The neighbourhood is better after 8pm.",
}


def choose_day_key(d: dict) -> tuple[str, str, str]:
    order = ["onsen", "hiking", "nature", "temple", "shrine", "castle", "garden",
             "flowers", "food", "anime", "shopping", "city"]
    for key in order:
        if key in d["tags"]:
            return (DAY_ITEM[key], DAY_AFTER[key], DAY_EVENING[key])
    return (DAY_ITEM["culture"], DAY_AFTER["culture"], DAY_EVENING["culture"])


# --------------------------------------------------------------------------
# Home
# --------------------------------------------------------------------------
def build_home() -> None:
    slides = [
        ("kanto-tokyo", "Tokyo", "After dark, the city becomes a set of small rooms.", "Kanto"),
        ("kansai-kyoto", "Kyoto", "Before eight, the old capital belongs to the people who live there.", "Kansai"),
        ("chubu-shirakawago", "Shirakawa-go", "Winter edits the valley down to roofs, smoke and light.", "Chubu"),
        ("okinawa-manza", "Okinawa", "A different Japan, measured in tides and ferry times.", "Okinawa"),
        ("hokkaido-furano", "Furano", "July in Hokkaido: lavender, long light and no hurry.", "Hokkaido"),
    ]
    slide_html = []
    for i, (img_slug, place, caption, region) in enumerate(slides):
        active = " is-active" if i == 0 else ""
        slide_html.append(f"""
        <div class="hero__slide{active}" data-hero-slide data-caption="{esc(place)} — {esc(caption)}" data-region="{esc(region)}">
          {img(img_slug, f"{place}, Japan", sizes="100vw", loading="eager" if i == 0 else "lazy", fetchpriority="high" if i == 0 else None)}
        </div>""")
    dots = "".join(
        f'<button type="button" data-hero-dot="{i}" aria-label="Show slide {i + 1}" aria-current="{"true" if i == 0 else "false"}"><i></i></button>'
        for i in range(len(slides))
    )

    routes = [
        ("Essential", "€39 / $45", "pacote-essencial.html", "Tokyo", "3 days", "8 stops", "kanto-tokyo", "A sharp first look at Tokyo: markets, old lanes, one big view and enough time to get lost on purpose."),
        ("Explorer", "€75 / $85", "pacote-explorador.html", "Tokyo + Kyoto", "6 days", "16 stops", "kansai-kyoto", "Two cities, two rhythms. Tokyo in layers, Kyoto before the crowds, with the rail between them already worked out."),
        ("Immersion", "€109 / $125", "pacote-imersao.html", "Tokyo + Kyoto + Osaka", "9 days", "24 stops", "kansai-osaka", "The full first journey: temples before breakfast, neon after dark, and a slower pace built into the middle."),
    ]
    route_cards = []
    for i, (name, price, href, cities, days, stops, image, desc) in enumerate(routes):
        dark = " journey-card--dark" if i == 1 else ""
        route_cards.append(f"""
        <a class="journey-card{dark}" href="{href}" data-reveal>
          <div class="journey-card__media">
            {img(image, f"{cities}, Japan", sizes="(max-width: 680px) 100vw, 33vw")}
            <span class="journey-card__badge pill pill--paper">{days}</span>
            <span class="journey-card__save" aria-hidden="true">{svg_pin()}</span>
          </div>
          <div class="journey-card__body">
            <div class="journey-card__top">
              <div>
                <span class="journey-card__eyebrow">Self-guided · {cities}</span>
                <h3 class="journey-card__title">{name}</h3>
              </div>
              <div class="journey-card__price">{price}<span>12-month access</span></div>
            </div>
            <p class="journey-card__desc">{desc}</p>
            <ul class="journey-card__meta"><li>{stops}</li><li>{days}</li><li>Digital guide</li></ul>
            <div class="journey-card__foot">
              <span class="journey-card__cta">View route {svg_arrow()}</span>
              <span class="journey-card__rating">{svg_star()} 4.9 · 128 trips</span>
            </div>
          </div>
        </a>""")

    region_cards = []
    for i, r in enumerate(REGIONS):
        cls = "region-card"
        if r["id"] == "hokkaido":
            cls += " region-card--lead"
        region_cards.append(f"""
        <a class="{cls}" href="{r['page']}" data-reveal>
          {img(r['heroSlug'], f"{r['name']}, Japan", sizes="(max-width: 560px) 100vw, 33vw")}
          <div class="region-card__top"><span class="mono">{r['count']:02d} PLACES</span><span class="region-card__jp">{r['jp']}</span></div>
          <div class="region-card__body">
            <span class="mono">{esc(r['tagline'])}</span>
            <h3 class="region-card__name">{esc(r['name'])}</h3>
            <div class="region-card__foot"><span>{r['guideCount']} field guides</span>{svg_north_east()}</div>
          </div>
        </a>""")
    region_cards.append("""
        <a class="region-card region-card--cta" href="destinations.html" data-reveal>
          <div class="region-card__top"><span class="mono">THE FULL ATLAS</span><span class="region-card__jp">全</span></div>
          <div class="region-card__body">
            <span class="mono">All nine regions, one searchable list</span>
            <h3 class="region-card__name">209 places,<br>properly edited.</h3>
            <div class="region-card__foot"><span>Open destinations</span>{svg_north_east()}</div>
          </div>
        </a>""")

    season_tabs = []
    season_panels = []
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    for i, season in enumerate(SEASONS):
        selected = "true" if i == 0 else "false"
        season_tabs.append(f"""
          <button class="season-tab" type="button" role="tab" aria-selected="{selected}" aria-controls="season-panel-{season['id']}" id="season-tab-{season['id']}" data-season-tab="{season['id']}">
            <span>{season['months']}</span>
            <strong>{season['name']}</strong>
          </button>""")
        month_html = "".join(
            f'<span class="{"is-on" if m in season["monthsOn"] else ""}">{m}</span>' for m in months
        )
        season_panels.append(f"""
        <article class="season-panel{' is-active' if i == 0 else ''}" id="season-panel-{season['id']}" role="tabpanel" aria-labelledby="season-tab-{season['id']}" data-season-panel="{season['id']}" {'hidden' if i else ''}>
          <div class="season-panel__media">
            {img(season['image'], f"{season['name']} in Japan", sizes="(max-width: 820px) 100vw, 50vw")}
            <span class="season-panel__caption">{season['jp']} · {season['months']}</span>
          </div>
          <div class="season-panel__body">
            <span class="badge-soft"><i></i>{season['name']} field notes</span>
            <h3>{esc(season['headline'])}</h3>
            <p>{esc(season['copy'])}</p>
            <div class="season-tags">{''.join(f'<span>{t}</span>' for t in season['tags'])}</div>
            <div class="season-months" aria-hidden="true">{month_html}</div>
            <div class="season-panel__actions">
              <a class="btn btn--light btn--small" href="seasonal.html">Open the season {svg_arrow()}</a>
              <a class="link-arrow link-arrow--light" href="journal.html">Read the field notes {svg_north_east()}</a>
            </div>
          </div>
        </article>""")

    interest_tiles = []
    for interest in INTERESTS:
        interest_tiles.append(f"""
        <a class="interest-tile" href="interest-{interest['id']}.html" data-reveal>
          {img(interest['image'], interest['name'], sizes="(max-width: 640px) 50vw, 20vw")}
          <span class="interest-tile__arrow">{svg_north_east()}</span>
          <div class="interest-tile__body">
            <span class="mono">{interest['id'].upper()}</span>
            <h3>{esc(interest['name'])}</h3>
          </div>
        </a>""")

    journal = JOURNAL
    lead = JOURNAL_PAGES[journal[0]["id"]]
    lead_html = f"""
      <a class="journal-lead" href="{journal[0]['page']}" data-reveal>
        {img(lead['image'], lead['headline'], sizes="(max-width: 840px) 100vw, 58vw")}
        <div class="journal-lead__body">
          <span class="mono">{journal[0]['name']} · {lead['read']} read</span>
          <h3>{esc(lead['headline'])}</h3>
          <p>{esc(lead['standfirst'])}</p>
        </div>
      </a>"""
    side = []
    for item in journal[1:4]:
        content = JOURNAL_PAGES[item["id"]]
        side.append(f"""
        <article>
          <a href="{item['page']}">{img(content['image'], content['headline'], sizes="94px", width=94)}</a>
          <div>
            <span class="mono">{item['name']}</span>
            <h3><a href="{item['page']}">{esc(content['headline'])}</a></h3>
            <p>{esc(content['standfirst'])}</p>
          </div>
        </article>""")

    reviews = [
        ("Elena & Marco", "Milan", "We came back with a notebook full of small places we would never have found. The Kyoto morning walk alone was worth the trip."),
        ("Priya", "London", "The map is the thing. I opened it on the train, picked a pin, and ended up in a neighbourhood I had never heard of."),
        ("Daniel", "Seattle", "The weather day saved us. When the mountain closed, the alternative was better than our original plan."),
        ("Sofia", "Lisbon", "First time in Japan and it never felt like a tour. It felt like a very well-read friend had written everything down."),
    ]
    review_cards = "".join(f"""
        <article class="review-card">
          <div class="review-card__stars" aria-label="5 out of 5">{svg_star() * 5}</div>
          <blockquote>“{esc(quote)}”</blockquote>
          <div class="review-card__by">
            <span class="review-card__avatar">{esc(name[:2].upper())}</span>
            <div><strong>{esc(name)}</strong><span>{esc(city)} · verified sample</span></div>
          </div>
        </article>""" for name, city, quote in reviews)

    body = f"""
    <section class="hero hero--carousel" aria-label="Kuroki Tours" data-hero-carousel>
      <div class="hero__slides" data-hero-slides>
        {''.join(slide_html)}
      </div>
      <div class="hero__scrim"></div>
      <div class="hero__inner container container--wide">
        <div class="hero__content">
          <p class="eyebrow hero__kicker">Nationwide field guides · 2026/27 edition</p>
          <h1 class="hero__title">
            <span class="line"><span>Japan,</span></span>
            <span class="line"><span>without the</span></span>
            <span class="line"><span><em>guesswork.</em></span></span>
          </h1>
          <div class="hero__sub">
            <p>Nine regions, 209 mapped places and field guides written like a friend lives there. Independent travel, with the details already handled.</p>
            <div class="hero__actions">
              <a class="btn btn--red" href="destinations.html">Explore the atlas {svg_arrow()}</a>
              <a class="btn btn--ghost-light" href="mapa.html">Open the map {svg_pin()}</a>
            </div>
          </div>
          <div class="hero__meta">
            <ul>
              <li class="mono"><span class="hero__meta-dot"></span>Hokkaido to Okinawa</li>
              <li class="mono">9 regions</li>
              <li class="mono">209 places</li>
              <li class="mono">69 field guides</li>
            </ul>
            <span class="scroll-cue">Scroll to roam <span aria-hidden="true"></span></span>
          </div>
        </div>
      </div>
      <p class="hero__caption" data-hero-caption><span class="mono">Kanto · 01 / 05</span><strong>Tokyo, after dark</strong></p>
      <div class="hero__carousel-controls" aria-label="Hero slideshow controls">
        <div class="hero__dots" data-hero-dots>{dots}</div>
        <button class="hero__arrow" type="button" data-hero-prev aria-label="Previous slide"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M19 12H5M11 18l-6-6 6-6"/></svg></button>
        <button class="hero__arrow" type="button" data-hero-next aria-label="Next slide"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button>
      </div>
    </section>

    <div class="ticker" aria-hidden="true">
      <div class="ticker__track">
        <span>Hokkaido</span><span>Tohoku</span><span>Kanto</span><span>Chubu</span><span>Kansai</span><span>Chugoku</span><span>Shikoku</span><span>Kyushu</span><span>Okinawa</span><span>209 places</span><span>69 field guides</span><span>No group tours</span>
        <span>Hokkaido</span><span>Tohoku</span><span>Kanto</span><span>Chubu</span><span>Kansai</span><span>Chugoku</span><span>Shikoku</span><span>Kyushu</span><span>Okinawa</span><span>209 places</span><span>69 field guides</span><span>No group tours</span>
      </div>
    </div>

    <section class="section home-intro-section" aria-labelledby="intro-title">
      <div class="container">
        <div class="home-prologue">
          <div class="home-prologue__media" data-reveal>
            {img("chubu-takayama", "Timber houses and sake breweries in Takayama", sizes="(max-width: 900px) 40vw, 30vw")}
            <span class="pill pill--glass">Takayama, Gifu</span>
            <div class="home-prologue__stamp"><span>Field note 014</span><span>36.14°N · 137.25°E</span></div>
          </div>
          <div class="home-prologue__body">
            <div data-reveal>
              <span class="eyebrow">01 / The idea</span>
              <h2 id="intro-title">One country. <em>Two hundred and nine</em> ways in.</h2>
            </div>
            <div class="home-prologue__cols">
              <div data-reveal><span class="mono">Leave the spreadsheet</span><p>Most Japan itineraries are a relay race between famous places. We build the other kind: a route with a morning market, a temple at opening, a train that follows the coast and enough empty space to follow a doorway you like.</p></div>
              <div data-reveal><span class="mono">Nine regions, one voice</span><p>From drift ice in Shiretoko to the coral shallows of Kerama, every place is written by the same small studio, with the same rules: no filler, no affiliate ranking, no pretending the weather can be booked.</p></div>
            </div>
            <div class="prologue-stats" data-reveal>
              <div><strong>209</strong><span>Places in the atlas</span></div>
              <div><strong>69</strong><span>Full field guides</span></div>
              <div><strong>9</strong><span>Regions</span></div>
              <div><strong>4</strong><span>Seasons, properly</span></div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section section--paper-2" id="routes" aria-labelledby="routes-title">
      <div class="container">
        {section_head("02 / Routes", "Three routes. <em>Twelve months</em> to use them.", "Our fixed self-guided journeys, in the order we recommend them. Each is a one-time purchase with twelve-month access, a live map and a short list of places we would actually go back to.", "Tokyo · Kyoto · Osaka", '<a class="btn btn--ghost btn--small" href="pacotes.html">Compare all routes ' + svg_arrow() + "</a>")}
        <div class="journey-grid section-body mt-3">
          {''.join(route_cards)}
        </div>
        <p class="city-note">Prices are one-time and include 12-month access. Spot counts are current for the 2026/27 edition. Every route includes a shorter selection, so you never need to see it all.</p>
      </div>
    </section>

    <section class="section section--white" id="regions" aria-labelledby="regions-title">
      <div class="container container--wide">
        {section_head("03 / Destinations", "The country, region by region.", "Nine regions, each with its own weather, food and way of moving. Start with the field guides; the full atlas is never more than one search away.", "209 places · 69 guides", '<a class="link-arrow" href="destinations.html">Open the full atlas ' + svg_north_east() + "</a>")}
        <div class="region-mosaic section-body mt-3">
          {''.join(region_cards)}
        </div>
      </div>
    </section>

    <section class="section season-section" id="seasons" aria-labelledby="seasons-title">
      <div class="container container--wide">
        {section_head("04 / Seasons", "A year, not a brochure.", "Japan changes completely four times a year. The panel is the short version: when to go, what is happening and which parts of the country are at their best.", "Spring · Summer · Autumn · Winter", '<a class="link-arrow link-arrow--light" href="seasonal.html">The seasonal guide ' + svg_north_east() + "</a>")}
        <div class="season-board" data-season-board>
          <div class="season-tabs" role="tablist" aria-label="Seasons">{''.join(season_tabs)}</div>
          {''.join(season_panels)}
        </div>
      </div>
    </section>

    <section class="section home-experiences" id="experiences" aria-labelledby="experiences-title">
      <div class="container container--wide">
        {section_head("05 / Experiences", "Ten ways into the country.", "Temples, shrines, castles, onsen, food, manga, gardens, hiking, shopping and flowers. Pick the thread and we will show you where it leads.", "10 interests · 209 places", '<a class="link-arrow" href="interests.html">All experiences ' + svg_north_east() + "</a>")}
        <div class="interest-grid section-body mt-3">
          {''.join(interest_tiles)}
        </div>
      </div>
    </section>

    <section class="home-map-section" aria-labelledby="map-title">
      <div class="nation-map">
        <div class="nation-map__map" data-map="home" aria-hidden="true"></div>
        <div class="nation-map__overlay">
          <span class="eyebrow">06 / The map</span>
          <h2 id="map-title">Every pin has a reason.</h2>
          <p>Two hundred and nine places, from the Okhotsk coast to the Yaeyama islands. Filter by region or interest, read the note, then hand the last mile to Google Maps.</p>
          <div class="nation-map__stats">
            <div><strong>209</strong><span>Places mapped</span></div>
            <div><strong>9</strong><span>Regions</span></div>
            <div><strong>69</strong><span>Field guides</span></div>
          </div>
          <div class="hero__actions">
            <a class="btn btn--red" href="mapa.html">Open the map {svg_pin()}</a>
            <a class="btn btn--ghost-light" href="destinations.html">Browse the atlas {svg_arrow()}</a>
          </div>
          <div class="nation-map__legend"><span><i></i>Onsen / food</span><span><i></i>Nature</span><span><i></i>Culture</span><span><i></i>City</span></div>
        </div>
      </div>
    </section>

    <section class="section home-journal" id="journal" aria-labelledby="journal-title">
      <div class="container">
        {section_head("07 / Journal", "Field notes from the road.", "Long reads, small observations and the occasional argument about where to eat. Written by the studio and a handful of people we trust.", "Twelve series · Updated monthly", '<a class="link-arrow" href="journal.html">All field notes ' + svg_north_east() + "</a>")}
        <div class="journal-feature-grid section-body mt-3">
          {lead_html}
          <div class="journal-side">{''.join(side)}</div>
        </div>
      </div>
    </section>

    <section class="section reviews-section" aria-labelledby="reviews-title">
      <div class="container container--wide">
        <div class="reviews-head">
          <div>
            <span class="eyebrow">08 / Travellers</span>
            <h2 id="reviews-title" style="margin-top:14px;">Notes from the people who went.</h2>
          </div>
          <p class="mono" style="max-width:34ch;color:var(--muted-dark);">Sample reviews created for this portfolio project. They are illustrative, not verified customer testimonials.</p>
        </div>
        <div class="reviews-grid" data-reviews-grid>{review_cards}</div>
        <p class="review-disclaimer">Sample editorial content · not verified client reviews · admin demo can replace these</p>
      </div>
    </section>

    <section class="section home-cta" aria-labelledby="cta-title">
      <div class="container">
        <div class="newsletter-band">
          <div>
            <span class="eyebrow eyebrow--plain" style="color:var(--season-accent-soft);">Postcards, monthly</span>
            <h2 id="cta-title" style="margin-top:14px;">One place, one meal, one practical note.</h2>
            <p>A short letter from the studio. No urgency, no countdown timers, no affiliate links disguised as recommendations.</p>
          </div>
          <form class="newsletter-form" data-newsletter novalidate>
            <label for="home-newsletter">Email address</label>
            <div class="newsletter-form__row">
              <input id="home-newsletter" type="email" name="email" placeholder="you@example.com" required>
              <button class="btn btn--light" type="submit">Send me postcards {svg_arrow()}</button>
            </div>
            <p class="newsletter-form__status" data-newsletter-status role="status"></p>
          </form>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        "Kuroki Tours — Japan, without the guesswork",
        "Nine regions, 209 mapped destinations and 69 field guides across Japan. Self-guided routes, a live map and seasonal notes from a small travel studio.",
        body,
        active="",
        og_image="assets/img/kanto-tokyo-1600.jpg",
        css=["assets/vendor/leaflet.css", "assets/vendor/MarkerCluster.css", "assets/vendor/MarkerCluster.Default.css"],
        map=True,
        atlas=True,
        preload_image="assets/img/kanto-tokyo-2400.jpg",
    )
    write("index.html", html_doc)


# --------------------------------------------------------------------------
# Destination and region pages
# --------------------------------------------------------------------------
def build_destination(d: dict) -> None:
    region = REGION[d["region"]]
    primary = next((t for t in d["tags"] if t in TAG_INTEREST), d["tags"][0])
    interest_id = TAG_INTEREST.get(primary, "temples")
    interest = next((i for i in INTERESTS if i["id"] == interest_id), INTERESTS[0])
    copy = DEST_COPY.get(d["cat"], DEST_COPY["culture"])
    morning, afternoon, evening = choose_day_key(d)
    related = [x for x in DESTINATIONS if x["region"] == d["region"] and x["page"] and x["name"] != d["name"]][:3]
    if len(related) < 3:
        related += [x for x in DESTINATIONS if x["page"] and x["name"] != d["name"] and x not in related][: 3 - len(related)]
    related_cards = "".join(dest_card(x) for x in related)
    tag_links = []
    for tag in d["tags"]:
        iid = TAG_INTEREST.get(tag)
        if iid:
            tag_links.append(f'<a class="pill pill--outline-light" href="interest-{iid}.html">{esc(TAG_LABEL[tag])}</a>')
    pin = html.escape(json.dumps({"lat": d["lat"], "lng": d["lng"], "name": d["name"], "page": d["page"], "region": region["name"], "slug": d["slug"]}, ensure_ascii=False), quote=True)
    best = {
        "nature": "2 nights", "culture": "1–2 nights", "onsen": "1 night", "food": "2 nights", "city": "2–3 nights"
    }.get(d["cat"], "1–2 nights")
    body = f"""
    <section class="dest-hero">
      <div class="dest-hero__media">
        {img(d['heroSlug'], f"{d['name']}, {region['name']}, Japan", sizes="100vw", loading="eager", fetchpriority="high")}
      </div>
      <div class="dest-hero__inner container container--wide">
        {crumbs([("Japan", "destinations.html"), (region["name"], region["page"]), (d["name"], None)])}
        <div class="dest-hero__top" style="margin-top:22px;">
          <span class="pill pill--glass">{esc(region['name'])}</span>
          {''.join(tag_links)}
        </div>
        <h1>{esc(d['name'])}</h1>
        <p class="dest-hero__lead">{esc(d['blurb'] or f"An atlas entry in {region['name']}, mapped and ready to fold into a route.")}</p>
        <div class="dest-hero__meta">
          <span>Field guide {d['name']}</span>
          <span>{esc(region['months'])}</span>
          <span>{d['lat']:.3f}°N · {d['lng']:.3f}°E</span>
          <a href="mapa.html?spot={d['slug']}">Open in map</a>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="dest-layout">
          <div class="dest-content">
            <div data-reveal>
              <span class="eyebrow">01 / The place</span>
              <h2 style="margin-top:16px;">Why {esc(d['name'])} belongs on the list.</h2>
              <div class="dest-prose mt-2">
                {p(d['blurb'] or f"{d['name']} is one of the {region['count']} places in our {region['name']} atlas: a stop worth building a day around, not just a pin on the way to somewhere else.")}
                {p(copy['second'].format(name=d['name']))}
                {p(f"The {region['name']} chapter of the atlas runs on a simple idea: {region['tagline'].lower()} We keep {d['name']} in the {('field guide' if d['page'] else 'atlas')} because it rewards the kind of traveller who would rather stay one night longer than see one more thing.")}
              </div>
            </div>

            <figure class="pull-quote" data-reveal>
              <p>“{esc(copy['quote'])}”</p>
              <cite>Kuroki field note · {esc(d['name'])}</cite>
            </figure>

            <div data-reveal>
              <span class="eyebrow">02 / A day, well spent</span>
              <h2 style="margin-top:16px;">The shape of the day.</h2>
              <div class="day-plan mt-2">
                <div class="day-plan__item"><span class="day-plan__time">07:30</span><div><h3>{esc(morning[0])}</h3><p>{esc(morning[1].format(name=d['name']))}</p></div></div>
                <div class="day-plan__item"><span class="day-plan__time">13:00</span><div><h3>The middle hours</h3><p>{esc(afternoon.format(name=d['name']))}</p></div></div>
                <div class="day-plan__item"><span class="day-plan__time">18:30</span><div><h3>Evening</h3><p>{esc(evening.format(name=d['name']))}</p></div></div>
              </div>
            </div>

            <div data-reveal>
              <span class="eyebrow">03 / Practical</span>
              <h2 style="margin-top:16px;">The details that matter.</h2>
              <div class="practical-grid">
                <div><span class="mono">Best months</span><p>{esc(region['months'])}</p></div>
                <div><span class="mono">Suggested stay</span><p>{best}. Add a night if you are coming from far away.</p></div>
                <div><span class="mono">Getting there</span><p>Main regional gateways: {esc(region['facts']['gateways'])}. Use the map pin for the last mile.</p></div>
                <div><span class="mono">With Kuroki</span><p>Fold {esc(d['name'])} into a <a href="plan-itineraries.html">custom itinerary</a> or use it as a day inside a fixed route.</p></div>
                <div><span class="mono">Access</span><p>The pin is approximate. Check seasonal roads, trail closures and the last bus before you commit the day.</p></div>
                <div><span class="mono">Pair it with</span><p>{esc(', '.join(x['name'] for x in related))}</p></div>
              </div>
            </div>

            <div data-reveal>
              <span class="eyebrow">04 / Nearby</span>
              <h2 style="margin-top:16px;">Keep going.</h2>
              <div class="dest-grid mt-2">{related_cards}</div>
            </div>

            <div class="article-foot">
              <a class="btn btn--ghost btn--small" href="{region['page']}">Back to {esc(region['name'])} {svg_arrow()}</a>
              <a class="link-arrow" href="mapa.html?spot={d['slug']}">Open {esc(d['name'])} on the map {svg_north_east()}</a>
            </div>
          </div>

          <aside class="side-sticky">
            <div class="side-card">
              <h2>Field notes</h2>
              <dl class="side-facts">
                <div><dt>Region</dt><dd>{esc(region['name'])}</dd></div>
                <div><dt>Prefectures</dt><dd>{region['facts']['prefectures']}</dd></div>
                <div><dt>Best months</dt><dd>{esc(region['months'])}</dd></div>
                <div><dt>Suggested stay</dt><dd>{best}</dd></div>
                <div><dt>Interest</dt><dd><a href="interest-{interest['id']}.html">{esc(interest['name'])}</a></dd></div>
              </dl>
            </div>
            <div class="side-map" data-map-single="{pin}" aria-label="Map of {esc(d['name'])}"></div>
            <div class="side-card side-card--ink">
              <h2>Build it into a trip</h2>
              <p>Tell us what you are trying to make happen — a first trip, a return visit, a slow week with one mountain in the middle.</p>
              <a class="btn btn--light btn--small" href="contacto.html?route={d['slug']}">Ask the studio {svg_arrow()}</a>
            </div>
            <div class="side-card">
              <h2>More {esc(region['name'])}</h2>
              <div class="side-links">
                {''.join(f'<a href="{x["page"]}">{esc(x["name"])}<span>Guide</span></a>' for x in related)}
                <a href="{region['page']}">All {region['count']} places<span>Region</span></a>
              </div>
            </div>
          </aside>
        </div>
      </div>
    </section>

    <section class="section section--paper-2">
      <div class="container">
        <div class="newsletter-band">
          <div>
            <span class="eyebrow eyebrow--plain" style="color:var(--season-accent-soft);">Next step</span>
            <h2 style="margin-top:14px;">Put {esc(d['name'])} in a route.</h2>
            <p>We can build a day, a week or three weeks around this place. No booking engine, no group flag — just a plan written for your dates.</p>
          </div>
          <div style="display:grid;gap:10px;">
            <a class="btn btn--red" href="contacto.html?route={d['slug']}">Start a plan {svg_arrow()}</a>
            <a class="btn btn--ghost-light" href="pacotes.html">See fixed routes</a>
          </div>
        </div>
      </div>
    </section>
"""
    schema = f'''  <script type="application/ld+json">{{"@context":"https://schema.org","@type":"TouristDestination","name":"{d['name']}","description":"{d['blurb'][:120]}","geo":{{"@type":"GeoCoordinates","latitude":{d['lat']},"longitude":{d['lng']}}},"address":{{"@type":"PostalAddress","addressCountry":"JP"}}}}</script>\n'''
    html_doc = page(
        f"{d['name']} — {region['name']} field guide | Kuroki Tours",
        d["blurb"][:155] if d["blurb"] else f"{d['name']} in {region['name']}, Japan: a mapped place in the Kuroki atlas with practical notes and nearby guides.",
        body,
        active="",
        og_image=f"assets/img/{d['heroSlug']}-1600.jpg",
        css=["assets/vendor/leaflet.css", "assets/vendor/MarkerCluster.css", "assets/vendor/MarkerCluster.Default.css"],
        map=True,
        schema=schema,
        preload_image=f"assets/img/{d['heroSlug']}-1600.jpg",
    )
    write(d["page"], html_doc)


def build_region(r: dict) -> None:
    all_places = [d for d in DESTINATIONS if d["region"] == r["id"]]
    guides = [d for d in all_places if d["page"]]
    guide_cards = "".join(dest_card(d, show_region=False) for d in guides)
    other_regions = [x for x in REGIONS if x["id"] != r["id"]]
    start = [x["id"] for x in REGIONS].index(r["id"])
    nearby = [other_regions[(start + i) % len(other_regions)] for i in (2, 4, 6)][:3]
    nearby_cards = "".join(f"""
      <a class="region-card" href="{n['page']}" data-reveal>
        {img(n['heroSlug'], n['name'], sizes="(max-width: 560px) 100vw, 33vw")}
        <div class="region-card__top"><span class="mono">{n['count']:02d} PLACES</span><span class="region-card__jp">{n['jp']}</span></div>
        <div class="region-card__body"><span class="mono">{esc(n['tagline'])}</span><h3 class="region-card__name">{esc(n['name'])}</h3><div class="region-card__foot"><span>{n['guideCount']} field guides</span>{svg_north_east()}</div></div>
      </a>""" for n in nearby)
    nav = "".join(
        f'<a href="{x["page"]}"{" aria-current=\"page\"" if x["id"] == r["id"] else ""}>{esc(x["name"])}</a>'
        for x in REGIONS
    )
    visual_secondary = guides[1] if len(guides) > 1 else all_places[1]
    body = f"""
    <section class="region-hero">
      <div class="region-hero__media">{img(r['heroSlug'], f"{r['name']}, Japan", sizes="100vw", loading="eager", fetchpriority="high")}</div>
      <div class="region-hero__inner container container--wide">
        {crumbs([("Japan", "destinations.html"), (r["name"], None)])}
        <div class="region-hero__main" style="margin-top:22px;">
          <div>
            <h1><span class="jp">{r['jp']}</span>{esc(r['name'])}</h1>
          </div>
          <div class="region-hero__side">
            <p>{esc(r['intro'])}</p>
            <div class="region-hero__meta">
              <span>{r['count']} places</span><span>{r['guideCount']} field guides</span><span>{esc(r['months'])}</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <nav class="region-nav" aria-label="Regions">
      <div class="region-nav__inner container container--wide">{nav}</div>
    </nav>

    <section class="section">
      <div class="container">
        <div class="region-intro">
          <aside class="region-intro__aside" data-reveal>
            <span class="eyebrow">The chapter</span>
            <h2>{esc(r['tagline'])}</h2>
            <p>{esc(r['intro'])}</p>
            <div class="region-intro__facts">
              <div><span class="mono">Prefectures</span><strong>{r['facts']['prefectures']}</strong></div>
              <div><span class="mono">Best months</span><strong>{esc(r['months'])}</strong></div>
              <div><span class="mono">Gateways</span><strong style="font-size:1rem;line-height:1.2;">{esc(r['facts']['gateways'])}</strong></div>
              <div><span class="mono">Signature</span><strong style="font-size:1rem;line-height:1.2;">{esc(r['facts']['signature'])}</strong></div>
            </div>
          </aside>
          <div class="region-intro__visual" data-reveal>
            {img(r['heroSlug'], f"{r['name']}, Japan", sizes="(max-width: 900px) 100vw, 55vw")}
            {img(visual_secondary['cardSlug'], visual_secondary['name'], sizes="(max-width: 620px) 40vw, 25vw")}
          </div>
        </div>
      </div>
    </section>

    <section class="section section--white">
      <div class="container">
        {section_head("Field guides", f"{r['guideCount']} ways into {esc(r['name'])}.", f"The full editorial guides for this region, each with a day plan, practical notes and a map pin. The atlas below holds all {r['count']} places.", f"{r['count']} places · {r['guideCount']} guides", '<a class="link-arrow" href="#atlas">Jump to the atlas ' + svg_north_east() + "</a>")}
        <div class="dest-grid section-body mt-3">{guide_cards}</div>
      </div>
    </section>

    <section class="section" id="atlas">
      <div class="container">
        {section_head("The atlas", f"All {r['count']} places in {esc(r['name'])}.", f"Search, filter by mood and open any place on the map. Places with a field guide have their own page; the rest are atlas entries with a pin and a region note.", "Search · filter · map", '<a class="link-arrow" href="destinations.html">The national atlas ' + svg_north_east() + "</a>")}
        <div class="section-body mt-3">{atlas(all_places, r['id'])}</div>
      </div>
    </section>

    <section class="map-band" aria-label="Map of {esc(r['name'])}">
      <div class="map-band__map" data-map="region" data-region="{r['id']}"></div>
      <div class="map-band__caption">
        <span class="mono">The region, mapped</span>
        <h2>{esc(r['name'])} in {r['count']} pins.</h2>
        <p>Clustered for clarity. Open a pin for the note and a transport hand-off. Some positions are approximate.</p>
        <a class="link-arrow mt-1" href="mapa.html?region={r['id']}">Open the full map {svg_north_east()}</a>
      </div>
    </section>

    <section class="section section--paper-2">
      <div class="container container--wide">
        {section_head("Nearby", "Keep moving.", "The regions that pair most naturally with this one, by train, ferry or a short flight.", "9 regions · one country")}
        <div class="region-mosaic section-body mt-3">{nearby_cards}</div>
      </div>
    </section>
"""
    html_doc = page(
        f"{r['name']} — destinations, field guides and map | Kuroki Tours",
        f"{r['count']} places in {r['name']}, Japan: {r['guideCount']} full field guides, a searchable atlas and an interactive map. {r['intro'][:110]}",
        body,
        active="",
        og_image=f"assets/img/{r['heroSlug']}-1600.jpg",
        css=["assets/vendor/leaflet.css", "assets/vendor/MarkerCluster.css", "assets/vendor/MarkerCluster.Default.css"],
        map=True,
        atlas=True,
        preload_image=f"assets/img/{r['heroSlug']}-1600.jpg",
    )
    write(r["page"], html_doc)


def build_destinations_index() -> None:
    region_cards = "".join(f"""
      <a class="dest-card" href="{r['page']}" data-reveal>
        <div class="dest-card__media">{img(r['heroSlug'], r['name'], sizes="(max-width: 760px) 50vw, 20vw")}<span class="dest-card__badge">{r['count']} places</span></div>
        <div class="dest-card__body"><span class="dest-card__region">{r['jp']}</span><h3 class="dest-card__title">{esc(r['name'])}</h3><p class="dest-card__note">{esc(r['tagline'])}</p><div class="dest-card__foot"><span>{r['guideCount']} guides</span>{svg_north_east()}</div></div>
      </a>""" for r in REGIONS)
    body = f"""
    <section class="hub-hero">
      <div class="hub-hero__inner container container--wide">
        {crumbs([("Home", "index.html"), ("Destinations", None)])}
        <h1 style="margin-top:22px;">Two hundred and nine places, <em>properly edited.</em></h1>
        <div class="hub-hero__lead">
          <p>Every destination in the Kuroki atlas, from the Okhotsk coast to the Yaeyama islands. Sixty-nine have full field guides; the rest are mapped, tagged and ready to fold into a route.</p>
          <span class="mono">9 regions<br>209 places<br>69 field guides<br>one search</span>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container container--wide">
        {section_head("Start with a region", "Nine chapters, one country.", "Each region has its own weather, food and pace. Open a chapter for the field guides, the full atlas and a map.", "Hokkaido → Okinawa")}
        <div class="dest-grid section-body mt-3">{region_cards}</div>
      </div>
    </section>

    <section class="section section--white" id="atlas">
      <div class="container">
        {section_head("The atlas", "Search all 209.", "Filter by region or mood, or type a name. Field guides open an editorial page; atlas entries open the map at the pin.", "Updated 2026.12", '<a class="link-arrow" href="mapa.html">Open the map ' + svg_north_east() + "</a>")}
        <div class="section-body mt-3">{atlas(DESTINATIONS, "all", show_region_filter=True)}</div>
      </div>
    </section>

    <section class="section section--paper-2">
      <div class="container">
        <div class="newsletter-band">
          <div><span class="eyebrow eyebrow--plain" style="color:var(--season-accent-soft);">Can't choose?</span><h2 style="margin-top:14px;">Tell us the kind of trip you want.</h2><p>We will send one route, not five. Include the dates, the pace and the thing you are most curious about.</p></div>
          <div style="display:grid;gap:10px;"><a class="btn btn--red" href="contacto.html">Start a conversation {svg_arrow()}</a><a class="btn btn--ghost-light" href="pacotes.html">See fixed routes</a></div>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        "Destinations — 209 places across Japan | Kuroki Tours",
        "Browse all 209 Kuroki destinations across nine Japanese regions. Search, filter, read the 69 field guides and open every place on the map.",
        body,
        active="",
        og_image="assets/img/kanto-hakone-1600.jpg",
        atlas=True,
    )
    write("destinations.html", html_doc)


# --------------------------------------------------------------------------
# Interests
# --------------------------------------------------------------------------
INTEREST_TAG = {
    "temples": "temple", "shrines": "shrine", "castles": "castle", "onsen": "onsen",
    "food": "food", "anime": "anime", "gardens": "garden", "hiking": "hiking",
    "shopping": "shopping", "flowers": "flowers",
}
INTEREST_GLYPH = {
    "temples": "寺", "shrines": "社", "castles": "城", "onsen": "湯", "food": "食",
    "anime": "漫", "gardens": "庭", "hiking": "山", "shopping": "買", "flowers": "花",
}


def interest_dests(iid: str, limit: int = 12) -> list[dict]:
    tag = INTEREST_TAG[iid]
    content = INTEREST_PAGES[iid]
    chosen = []
    for name in content["featured"]:
        d = BY_NAME.get(name)
        if d and d not in chosen:
            chosen.append(d)
    for d in DESTINATIONS:
        if tag in d["tags"] and d not in chosen:
            chosen.append(d)
    for d in DESTINATIONS:
        if d not in chosen:
            chosen.append(d)
    return chosen[:limit]


def build_interests_index() -> None:
    cards = []
    for index, interest in enumerate(INTERESTS, 1):
        content = INTEREST_PAGES[interest["id"]]
        cards.append(f"""
        <a class="interest-card" href="interest-{interest['id']}.html" data-reveal>
          {img(interest['image'], f"{interest['name']} in Japan", sizes="(max-width: 900px) 40vw, 20vw")}
          <div class="interest-card__body">
            <span class="mono">{index:02d} · {esc(interest['id'].upper())}</span>
            <h2>{esc(interest['name'])}</h2>
            <p>{esc(interest['intro'])}</p>
            <span class="interest-card__link">Open the thread {svg_north_east()}</span>
          </div>
        </a>""")
    body = f"""
    <section class="hub-hero">
      <div class="hub-hero__inner container container--wide">
        {crumbs([("Home", "index.html"), ("Experiences", None)])}
        <h1 style="margin-top:22px;">Ten ways to <em>read the country.</em></h1>
        <div class="hub-hero__lead">
          <p>Japan is not one subject. It is temples and arcades, mountain trails and market counters, gardens designed for sitting still and trains designed for leaving. Pick the thread you are actually curious about; the atlas will follow.</p>
          <span class="mono">10 interests<br>209 places<br>69 field guides<br>no affiliate ranking</span>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container container--wide">
        {section_head("The threads", "Choose your obsession.", "Each interest has a short argument, a set of places we would actually go back to, and the seasonal notes that change the answer.", "Temples → Flowers")}
        <div class="interest-hub-grid section-body mt-3">{''.join(cards)}</div>
      </div>
    </section>

    <section class="section section--paper-2">
      <div class="container">
        <div class="newsletter-band">
          <div><span class="eyebrow eyebrow--plain" style="color:var(--season-accent-soft);">Cross-thread</span><h2 style="margin-top:14px;">Build a trip around one interest.</h2><p>Tell us the subject — pottery, pilgrimage, mountain huts, kissaten — and we will shape a route that takes it seriously without turning it into homework.</p></div>
          <div style="display:grid;gap:10px;"><a class="btn btn--red" href="contacto.html">Ask the studio {svg_arrow()}</a><a class="btn btn--ghost-light" href="plan.html">How planning works</a></div>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        "Experiences — ten ways into Japan | Kuroki Tours",
        "Temples, shrines, castles, onsen, food, manga, gardens, hiking, shopping and flowers: ten edited ways into Japan, with places, seasonal notes and field guides.",
        body,
        active="experiences",
        og_image="assets/img/experience-temple-1600.jpg",
        atlas=True,
    )
    write("interests.html", html_doc)


def build_interest(iid: str) -> None:
    interest = next(i for i in INTERESTS if i["id"] == iid)
    content = INTEREST_PAGES[iid]
    destinations = interest_dests(iid)
    cards = "".join(dest_card(d, show_region=True) for d in destinations[:8])
    others = [i for i in INTERESTS if i["id"] != iid][:4]
    other_cards = "".join(f"""
      <a class="interest-card" href="interest-{o['id']}.html" data-reveal>
        {img(o['image'], o['name'], sizes="(max-width: 900px) 40vw, 20vw")}
        <div class="interest-card__body">
          <span class="mono">ALSO</span>
          <h2>{esc(o['name'])}</h2>
          <p>{esc(o['intro'])}</p>
          <span class="interest-card__link">Open {svg_north_east()}</span>
        </div>
      </a>""" for o in others)
    tag = INTEREST_TAG[iid]
    region_counts = []
    for r in REGIONS:
        count = sum(1 for d in DESTINATIONS if d["region"] == r["id"] and tag in d["tags"])
        if count:
            region_counts.append(f"<li><a href=\"{r['page']}\">{esc(r['name'])}<span>{count:02d} places</span></a></li>")
    glyph = INTEREST_GLYPH[iid]
    body = f"""
    <section class="dest-hero">
      <div class="dest-hero__media">{img(interest['image'], f"{interest['name']} in Japan", sizes="100vw", loading="eager", fetchpriority="high")}</div>
      <div class="dest-hero__inner container container--wide">
        {crumbs([("Japan", "destinations.html"), ("Experiences", "interests.html"), (interest["name"], None)])}
        <div class="dest-hero__top" style="margin-top:22px;"><span class="pill pill--glass">{esc(interest['name'])}</span><span class="pill pill--glass">{glyph}</span></div>
        <h1>{esc(content['headline'])}</h1>
        <p class="dest-hero__lead">{esc(content['intro'])}</p>
        <div class="dest-hero__meta">
          <span>{sum(1 for d in DESTINATIONS if tag in d['tags'])} places tagged</span>
          <span>Nine regions</span>
          <a href="destinations.html">Full atlas</a>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="dest-layout">
          <div class="dest-content">
            <div data-reveal>
              <span class="eyebrow">01 / The argument</span>
              <h2 style="margin-top:16px;">Where the thread leads.</h2>
              <div class="dest-prose mt-2">
                {p(content['guide'])}
                {p(f"These are the {len(destinations)} places we would start with. They are not a ranking: some are famous, some are barely visited, and some are simply the right place to understand why people care about {interest['name'].lower()} in the first place.")}
              </div>
            </div>

            <figure class="pull-quote" data-reveal>
              <p>“{esc(content['season'])}”</p>
              <cite>Seasonal note · {esc(interest['name'])}</cite>
            </figure>

            <div data-reveal>
              <span class="eyebrow">02 / The places</span>
              <h2 style="margin-top:16px;">Start here, then wander.</h2>
              <div class="dest-grid mt-2">{cards}</div>
            </div>

            <div data-reveal>
              <span class="eyebrow">03 / By region</span>
              <h2 style="margin-top:16px;">The country, sorted by chapter.</h2>
              <ul class="region-list mt-2">{''.join(region_counts)}</ul>
            </div>

            <div class="article-foot">
              <a class="btn btn--ghost btn--small" href="interests.html">All experiences {svg_arrow()}</a>
              <a class="link-arrow" href="destinations.html">Open the 209 {svg_north_east()}</a>
            </div>
          </div>

          <aside class="side-sticky">
            <div class="side-card">
              <h2>The short version</h2>
              <dl class="side-facts">
                <div><dt>Interest</dt><dd>{esc(interest['name'])}</dd></div>
                <div><dt>Places tagged</dt><dd>{sum(1 for d in DESTINATIONS if tag in d['tags'])}</dd></div>
                <div><dt>Best season</dt><dd>{esc(content['season'].split('.')[0])}.</dd></div>
                <div><dt>With Kuroki</dt><dd><a href="plan-itineraries.html">Build an itinerary</a></dd></div>
              </dl>
            </div>
            <div class="side-card side-card--ink">
              <h2>Make it a route</h2>
              <p>We can keep the theme and lose the checklist: one place a day, room for weather and a long lunch.</p>
              <a class="btn btn--light btn--small" href="contacto.html?interest={iid}">Ask the studio {svg_arrow()}</a>
            </div>
            <div class="side-card">
              <h2>Other threads</h2>
              <div class="side-links">
                {''.join(f'<a href="interest-{o["id"]}.html">{esc(o["name"])}<span>Open</span></a>' for o in others)}
              </div>
            </div>
          </aside>
        </div>
      </div>
    </section>

    <section class="section section--paper-2">
      <div class="container container--wide">
        {section_head("Keep going", "Other ways in.", "The same country, a different set of eyes.", "Four more threads")}
        <div class="interest-hub-grid section-body mt-3">{other_cards}</div>
      </div>
    </section>
"""
    html_doc = page(
        f"{interest['name']} in Japan — places, seasons and field guides | Kuroki Tours",
        f"{interest['name']} in Japan: {len(destinations)} places, seasonal notes and practical advice from the Kuroki atlas.",
        body,
        active="experiences",
        og_image=f"assets/img/{interest['image']}-1600.jpg",
        atlas=True,
        preload_image=f"assets/img/{interest['image']}-1600.jpg",
    )
    write(f"interest-{iid}.html", html_doc)


# --------------------------------------------------------------------------
# Plan
# --------------------------------------------------------------------------
PLAN_ORDER = ["before-you-go", "itineraries", "tours", "learn-japan", "transport", "stay", "living"]


def build_plan_index() -> None:
    cards = []
    for index, key in enumerate(PLAN_ORDER, 1):
        content = PLAN_PAGES[key]
        cards.append(f"""
        <a class="plan-card" href="plan-{key}.html" data-reveal>
          <span class="plan-card__num">{index:02d} / THE PRACTICAL</span>
          <h2>{esc(key.replace('-', ' ').title())}</h2>
          <p>{esc(content['headline'])} {esc(content['intro'][:150])}…</p>
          <span class="plan-card__go"><span>Read the guide</span>{svg_north_east()}</span>
        </a>""")
    body = f"""
    <section class="hub-hero">
      <div class="hub-hero__inner container container--wide">
        {crumbs([("Home", "index.html"), ("Plan your trip", None)])}
        <h1 style="margin-top:22px;">The unglamorous pages, <em>done properly.</em></h1>
        <div class="hub-hero__lead">
          <p>Most of the friction in a Japan trip is predictable: the rail pass maths, the cash, the one bus that leaves before you are ready. This is the advice we send clients before they fly — and the advice we would want ourselves.</p>
          <span class="mono">7 chapters<br>No affiliate rankings<br>No booking engine<br>Weather days included</span>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container container--wide">
        {section_head("The planning shelf", "Seven chapters, in order.", "Read them before you book, or dip in when a decision needs making. The route pages are the fun part; these are the ones that save the trip.", "Before you go → Living in Japan")}
        <div class="plan-grid section-body mt-3">{''.join(cards)}</div>
      </div>
    </section>

    <section class="section section--paper-2">
      <div class="container">
        <div class="newsletter-band">
          <div><span class="eyebrow eyebrow--plain" style="color:var(--season-accent-soft);">Pre-departure</span><h2 style="margin-top:14px;">One page, no doom scroll.</h2><p>Kuroki clients get a one-page emergency sheet and a pre-departure call. Not a 40-tab spreadsheet. Not a group chat.</p></div>
          <div style="display:grid;gap:10px;"><a class="btn btn--red" href="contacto.html">Talk to the studio {svg_arrow()}</a><a class="btn btn--ghost-light" href="plan-before-you-go.html">Start with before you go</a></div>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        "Plan your trip to Japan — the practical chapters | Kuroki Tours",
        "Seven planning chapters for Japan: before you go, itineraries, private days, etiquette, transport, where to stay and longer stays.",
        body,
        active="plan",
        og_image="assets/img/kanto-tokyo-1600.jpg",
    )
    write("plan.html", html_doc)


def build_plan(key: str) -> None:
    content = PLAN_PAGES[key]
    index = PLAN_ORDER.index(key) + 1
    sections = []
    for heading, items in content["sections"]:
        lis = "".join(f"<li>{esc(item)}</li>" for item in items)
        sections.append(f"<h2>{esc(heading)}</h2><ul>{lis}</ul>")
    others = [k for k in PLAN_ORDER if k != key]
    other_links = "".join(
        f'<a href="plan-{k}.html">{esc(k.replace("-", " ").title())}<span>{PLAN_ORDER.index(k) + 1:02d}</span></a>'
        for k in others
    )
    body = f"""
    <section class="article-hero">
      <div class="container">
        {crumbs([("Home", "index.html"), ("Plan", "plan.html"), (key.replace('-', ' ').title(), None)])}
        <div class="article-hero__meta" style="margin-top:20px;"><span>{index:02d} / {len(PLAN_ORDER):02d}</span><span>Planning</span><span>Updated 2026.12</span></div>
        <h1>{esc(content['headline'])}</h1>
        <p class="article-hero__standfirst">{esc(content['intro'])}</p>
      </div>
    </section>

    <section class="article-body">
      <div class="container">
        <div class="article-layout">
          <div>
            <div class="prose" data-reveal>
              {''.join(sections)}
              <blockquote>{esc(content['note'])}</blockquote>
            </div>
            <div class="article-foot">
              <a class="btn btn--ghost btn--small" href="plan.html">All planning chapters {svg_arrow()}</a>
              <a class="link-arrow" href="plan-before-you-go.html">Before you go {svg_north_east()}</a>
            </div>
          </div>
          <aside class="article-aside">
            <h2>Planning shelf</h2>
            <div class="side-links">{other_links}</div>
            <a href="contacto.html">Ask a human {svg_north_east()}</a>
          </aside>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        f"{key.replace('-', ' ').title()} — Japan planning | Kuroki Tours",
        content["intro"][:155],
        body,
        active="plan",
        og_image="assets/img/kanto-tokyo-1600.jpg",
    )
    write(f"plan-{key}.html", html_doc)


# --------------------------------------------------------------------------
# Journal
# --------------------------------------------------------------------------
def build_journal_index() -> None:
    cards = []
    for index, series in enumerate(JOURNAL, 1):
        content = JOURNAL_PAGES[series["id"]]
        cards.append(f"""
        <a class="series-card" href="{series['page']}" data-reveal>
          <span class="series-card__num">{index:02d} / SERIES</span>
          <h2>{esc(series['name'])}</h2>
          <p>{esc(series['intro'])}</p>
          <span class="series-card__meta"><span>{esc(content['tag'])}</span><span>{esc(content['read'])} read</span></span>
        </a>""")
    lead_series = JOURNAL[0]
    lead = JOURNAL_PAGES[lead_series["id"]]
    recent = JOURNAL[1:4]
    recent_rows = "".join(f"""
      <a class="news-row" href="{s['page']}">
        <span class="news-row__date">{esc(JOURNAL_PAGES[s['id']]['date'])}</span>
        <span><h2>{esc(JOURNAL_PAGES[s['id']]['headline'])}</h2><p>{esc(s['intro'])}</p></span>
        <span class="news-row__tag">{esc(JOURNAL_PAGES[s['id']]['tag'])}</span>
      </a>""" for s in recent)
    body = f"""
    <section class="hub-hero">
      <div class="hub-hero__inner container container--wide">
        {crumbs([("Home", "index.html"), ("Journal", None)])}
        <h1 style="margin-top:22px;">Field notes, <em>not content.</em></h1>
        <div class="hub-hero__lead">
          <p>Twelve series about the parts of Japan that do not fit on a highlights page: rebuilding a coast, sleeping in a mountain hut, eating alone at a counter, taking the local train because it is the point.</p>
          <span class="mono">12 series<br>Updated monthly<br>Written by the studio<br>No sponsored posts</span>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        {section_head("The lead story", lead['headline'], lead['standfirst'], f"{lead_series['name']} · {lead['read']} read", '<a class="link-arrow" href="' + lead_series['page'] + '">Read the piece ' + svg_north_east() + "</a>")}
        <a class="journal-lead section-body mt-3" href="{lead_series['page']}" data-reveal>
          {img(lead['image'], lead['headline'], sizes="(max-width: 900px) 100vw, 60vw")}
          <div class="journal-lead__body">
            <span class="mono">{esc(lead_series['name'])} · {esc(lead['date'])}</span>
            <h2>{esc(lead['headline'])}</h2>
            <p>{esc(lead['standfirst'])}</p>
          </div>
        </a>
      </div>
    </section>

    <section class="section section--white">
      <div class="container container--wide">
        {section_head("The series", "Twelve running arguments.", "Some are practical, some are personal, all are edited. Start anywhere; the archive is the point.", "3.11 Recovery → Seasonal field notes")}
        <div class="journal-hub-grid section-body mt-3">{''.join(cards)}</div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        {section_head("Recently", "Newer notes.", "The most recent pieces from the series, in publication order.", "Updated December 2026")}
        <div class="news-list section-body mt-3">{recent_rows}</div>
      </div>
    </section>

    <section class="section section--paper-2">
      <div class="container">
        <div class="newsletter-band">
          <div><span class="eyebrow eyebrow--plain" style="color:var(--season-accent-soft);">Postcards</span><h2 style="margin-top:14px;">One letter a month.</h2><p>A place, a meal and one practical note. Written in the studio, not generated from a content calendar.</p></div>
          <div style="display:grid;gap:10px;"><a class="btn btn--red" href="newsletter.html">Read the postcards {svg_arrow()}</a><a class="btn btn--ghost-light" href="news.html">Travel news</a></div>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        "Journal — field notes from Japan | Kuroki Tours",
        "Twelve editorial series about Japan: recovery reports from Tohoku, wild places, mountain huts, small luxuries, solo travel and the local train.",
        body,
        active="journal",
        og_image="assets/img/tohoku-matsushima-1600.jpg",
    )
    write("journal.html", html_doc)


def build_series(series: dict) -> None:
    content = JOURNAL_PAGES[series["id"]]
    other_series = [s for s in JOURNAL if s["id"] != series["id"]][:6]
    dispatches = "".join(f"""
      <div class="dispatch">
        <span class="mono">{i:02d}</span>
        <div><h2>{esc(title)}</h2><p>{esc(text)}</p></div>
      </div>""" for i, (title, text) in enumerate(content['dispatches'], 1))
    index = JOURNAL.index(series) + 1
    body = f"""
    <section class="article-hero">
      <div class="container">
        {crumbs([("Home", "index.html"), ("Journal", "journal.html"), (series["name"], None)])}
        <div class="article-hero__meta" style="margin-top:20px;"><span>{index:02d} / SERIES</span><span>{esc(content['tag'])}</span><span>{esc(content['date'])}</span><span>{esc(content['read'])} read</span></div>
        <h1>{esc(content['headline'])}</h1>
        <p class="article-hero__standfirst">{esc(content['standfirst'])}</p>
        <figure class="article-cover">
          {img(content['image'], content['headline'], sizes="(max-width: 1100px) 100vw, 1100px", loading="eager", fetchpriority="high")}
          <figcaption>{esc(series['name'])} · illustration photograph</figcaption>
        </figure>
      </div>
    </section>

    <section class="article-body">
      <div class="container">
        <div class="article-layout">
          <div>
            <div class="article-body__meta" style="margin-bottom:22px;"><span class="mono">By {esc(content['author'])}</span></div>
            <div class="prose" data-reveal>
              {''.join(f'<p>{esc(par)}</p>' for par in content['lead'])}
              <blockquote>{esc(content['quote'])}</blockquote>
            </div>
            <div class="dispatch-list" data-reveal>
              <span class="eyebrow">Field notes</span>
              <h2 style="margin:12px 0 20px;">Three practical asides.</h2>
              {dispatches}
            </div>
            <div class="article-foot">
              <a class="btn btn--ghost btn--small" href="journal.html">All field notes {svg_arrow()}</a>
              <span class="mono">Next: {esc(JOURNAL[(index) % len(JOURNAL)]['name'])}</span>
            </div>
          </div>
          <aside class="article-aside">
            <h2>The series</h2>
            <p>{esc(series['intro'])}</p>
            <div class="side-links">
              {''.join(f'<a href="{s["page"]}">{esc(s["name"])}<span>{JOURNAL.index(s) + 1:02d}</span></a>' for s in other_series)}
            </div>
            <a href="newsletter.html">Get the next one {svg_north_east()}</a>
          </aside>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        f"{series['name']} — {content['headline']} | Kuroki Tours",
        content["standfirst"][:155],
        body,
        active="journal",
        og_image=f"assets/img/{content['image']}-1600.jpg",
        preload_image=f"assets/img/{content['image']}-1600.jpg",
    )
    write(series["page"], html_doc)


# --------------------------------------------------------------------------
# News
# --------------------------------------------------------------------------
def build_news_index() -> None:
    rows = []
    for index, item in enumerate(NEWS):
        content = NEWS_PAGES[item["id"]]
        rows.append(f"""
        <a class="news-row" href="{item['page']}" data-reveal>
          <span class="news-row__date">{esc(content['date'])}</span>
          <span><h2>{esc(content['headline'])}</h2><p>{esc(content['standfirst'])}</p></span>
          <span class="news-row__tag">{esc(content['tag'])}</span>
        </a>""")
    body = f"""
    <section class="hub-hero">
      <div class="hub-hero__inner container container--wide">
        {crumbs([("Home", "index.html"), ("News &amp; alerts", None)])}
        <h1 style="margin-top:22px;">The slow newsroom, <em>by design.</em></h1>
        <div class="hub-hero__lead">
          <p>Travel news, seasonal reports and a calm directory for the things that can go wrong. We update when there is something useful to say, not because a calendar says so.</p>
          <span class="mono">Travel news<br>Disaster alerts<br>Restoration watch<br>Cherry &amp; autumn 2026</span>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        {section_head("The desk", "Five standing pages.", "A newsroom small enough to read. Operational details change; verify anything that matters before you travel.", "Updated 2026.12")}
        <div class="news-list section-body mt-3">{''.join(rows)}</div>
        <p class="demo-note"><strong>Demo newsroom.</strong> This is a portfolio project. Dates, schedules and operational details are illustrative; always check official operators, the JMA and local tourism boards.</p>
      </div>
    </section>

    <section class="section section--paper-2">
      <div class="container">
        <div class="newsletter-band">
          <div><span class="eyebrow eyebrow--plain" style="color:var(--season-accent-soft);">Alerts, without the noise</span><h2 style="margin-top:14px;">The useful version of the news.</h2><p>We track the things that change a trip: rail terms, timed entries, seasonal closures, and the weather windows that matter.</p></div>
          <div style="display:grid;gap:10px;"><a class="btn btn--red" href="newsletter.html">Join the postcards {svg_arrow()}</a><a class="btn btn--ghost-light" href="seasonal.html">Seasonal guide</a></div>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        "Japan travel news, alerts and seasonal reports | Kuroki Tours",
        "Japan travel news for 2026/27: rail and reservation changes, disaster preparedness, restoration projects and seasonal reports.",
        body,
        og_image="assets/img/kanto-tokyo-1600.jpg",
    )
    write("news.html", html_doc)


def build_news_page(item: dict) -> None:
    content = NEWS_PAGES[item["id"]]
    body_sections = "".join(f"<h2>{esc(h)}</h2><p>{esc(t)}</p>" for h, t in content["body"])
    others = [n for n in NEWS if n["id"] != item["id"]]
    other_links = "".join(f'<a href="{n["page"]}">{esc(n["name"])}<span>{esc(NEWS_PAGES[n["id"]]["tag"])}</span></a>' for n in others)
    body = f"""
    <section class="article-hero">
      <div class="container">
        {crumbs([("Home", "index.html"), ("News", "news.html"), (item["name"], None)])}
        <div class="article-hero__meta" style="margin-top:20px;"><span>{esc(content['date'])}</span><span>{esc(content['tag'])}</span><span>Kuroki desk</span></div>
        <h1>{esc(content['headline'])}</h1>
        <p class="article-hero__standfirst">{esc(content['standfirst'])}</p>
        <figure class="article-cover">
          {img(content['image'], content['headline'], sizes="(max-width: 1100px) 100vw, 1100px", loading="eager", fetchpriority="high")}
          <figcaption>Kuroki news desk · illustrative photograph</figcaption>
        </figure>
      </div>
    </section>

    <section class="article-body">
      <div class="container">
        <div class="article-layout">
          <div>
            <div class="prose" data-reveal>{body_sections}</div>
            <p class="demo-note"><strong>Editorial demo.</strong> {esc(content['note'])}</p>
            <div class="article-foot">
              <a class="btn btn--ghost btn--small" href="news.html">Back to the desk {svg_arrow()}</a>
              <a class="link-arrow" href="news-disaster-alerts.html">Safety directory {svg_north_east()}</a>
            </div>
          </div>
          <aside class="article-aside">
            <h2>More from the desk</h2>
            <div class="side-links">{other_links}</div>
            <a href="newsletter.html">Monthly postcards {svg_north_east()}</a>
          </aside>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        f"{item['name']} — {content['headline']} | Kuroki Tours",
        content["standfirst"][:155],
        body,
        og_image=f"assets/img/{content['image']}-1600.jpg",
        preload_image=f"assets/img/{content['image']}-1600.jpg",
    )
    write(item["page"], html_doc)


# --------------------------------------------------------------------------
# Seasonal
# --------------------------------------------------------------------------
MONTH_NOTES = {
    "January": "Cold, clear and quiet. Snow country is at its best; Kyoto before nine is empty. Humpbacks arrive in Okinawa.",
    "February": "The deepest snow and the thinnest crowds outside ski resorts. Sapporo Snow Festival; plum begins in the south.",
    "March": "The first cherry opens in Tokyo and Kyoto. Weather is volatile; keep a flex day and a warm layer.",
    "April": "Peak blossom moves north. Wisteria begins, hiking opens in the lower Alps, and Golden Week looms at the end.",
    "May": "Green, warm and busy for the first ten days. Hokkaido is fresh; Okinawa is already swimming.",
    "June": "The rainy season in most of Honshu. Gardens are lush and crowds thin; Hokkaido stays dry and bright.",
    "July": "Festival season, alpine trails and lavender in Furano. Cities are hot; the mountains are the answer.",
    "August": "Obon, fireworks and the hottest month. Go high, go north, or go slowly. Book mountain huts early.",
    "September": "The first colour in Daisetsuzan. Typhoon season peaks; keep island ferries flexible.",
    "October": "The best month to travel. Colour through Tohoku and the Alps, cool air, serious food.",
    "November": "Kyoto and Tokyo turn. The famous gardens are busy; the subtemples are not. Book accommodation early.",
    "December": "The year edits itself down. Snow in Hokkaido, structure in the gardens, crab and hot pot on every table.",
}


def build_seasonal() -> None:
    rows = []
    for i, season in enumerate(SEASONS, 1):
        lis = "".join(f"<li>{esc(h)}</li>" for h in season["highlights"])
        rows.append(f"""
        <article class="season-index__row" data-reveal>
          <div class="season-index__media">
            {img(season['image'], f"{season['name']} in Japan", sizes="(max-width: 900px) 100vw, 42vw")}
            <span class="season-index__num">0{i} / {season['jp']} · {esc(season['months'])}</span>
          </div>
          <div class="season-index__body">
            <span class="mono">{esc(season['months'])}</span>
            <h2>{esc(season['headline'])}</h2>
            <p>{esc(season['copy'])}</p>
            <ul>{lis}</ul>
            <div class="mt-2" style="display:flex;gap:12px;flex-wrap:wrap;">
              <a class="btn btn--ghost btn--small" href="destinations.html">Find places for {season['name'].lower()} {svg_arrow()}</a>
              <a class="link-arrow" href="journal.html">Field notes {svg_north_east()}</a>
            </div>
          </div>
        </article>""")
    month_cells = "".join(f"""
      <article class="season-month">
        <span class="mono">{month[:3].upper()}</span>
        <strong>{esc(month)}</strong>
        <p>{esc(note)}</p>
      </article>""" for month, note in MONTH_NOTES.items())
    seasonal_news = [n for n in NEWS if n["id"] in ("cherry-2026", "autumn-2026")]
    news_links = "".join(f"""
      <a class="news-row" href="{n['page']}">
        <span class="news-row__date">{esc(NEWS_PAGES[n['id']]['date'])}</span>
        <span><h2>{esc(NEWS_PAGES[n['id']]['headline'])}</h2><p>{esc(NEWS_PAGES[n['id']]['standfirst'])}</p></span>
        <span class="news-row__tag">{esc(NEWS_PAGES[n['id']]['tag'])}</span>
      </a>""" for n in seasonal_news)
    body = f"""
    <section class="hub-hero">
      <div class="hub-hero__inner container container--wide">
        {crumbs([("Home", "index.html"), ("Seasons", None)])}
        <h1 style="margin-top:22px;">The year, in <em>four movements.</em></h1>
        <div class="hub-hero__lead">
          <p>Japan does not have one high season; it has a calendar that moves north and uphill. This is the honest version: what each season is good at, what it costs you, and where the weather is likely to change the plan.</p>
          <span class="mono">Spring · Summer · Autumn · Winter<br>Cherry &amp; autumn 2026<br>Month-by-month notes<br>Updated 2026.12</span>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        {section_head("The calendar", "Four seasons, not four brochures.", "Every season has an argument. The trick is to match it to the trip you actually want, not the one the photos promise.", "March → February")}
        <div class="season-index section-body mt-3">{''.join(rows)}</div>
      </div>
    </section>

    <section class="section section--white">
      <div class="container">
        {section_head("Month by month", "A year in twelve notes.", "The short version of what is happening, where, and what it means for a route.", "January → December")}
        <div class="season-month-grid section-body mt-3">{month_cells}</div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        {section_head("Seasonal reports", "The years we have notes for.", "Cherry 2026 and autumn 2026, with timing, crowds and the places that held up better than expected.", "Two reports", '<a class="link-arrow" href="news.html">All news ' + svg_north_east() + "</a>")}
        <div class="news-list section-body mt-3">{news_links}</div>
      </div>
    </section>

    <section class="section section--paper-2">
      <div class="container">
        <div class="newsletter-band">
          <div><span class="eyebrow eyebrow--plain" style="color:var(--season-accent-soft);">Seasonal postcards</span><h2 style="margin-top:14px;">When the calendar changes, we write.</h2><p>One letter a month: what is blooming, what is closed, and where we would go with the same dates as you.</p></div>
          <div style="display:grid;gap:10px;"><a class="btn btn--red" href="newsletter.html">Join the postcards {svg_arrow()}</a><a class="btn btn--ghost-light" href="plan-itineraries.html">See sample routes</a></div>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        "Seasons in Japan — a year of travel, month by month | Kuroki Tours",
        "Japan season by season: cherry blossom, summer festivals, autumn colour and winter snow, with month-by-month notes and 2026 reports.",
        body,
        active="seasons",
        og_image="assets/img/season-spring-1600.jpg",
    )
    write("seasonal.html", html_doc)


# --------------------------------------------------------------------------
# Community, institutional, credits, 404
# --------------------------------------------------------------------------
def build_forum() -> None:
    threads = [
        ("First trip, ten days in late October — sanity check", "We land in Tokyo on the 18th, leave from Osaka on the 28th. Two adults, one suitcase each, no fixed bucket list beyond 'eat well and see some autumn colour'. Is Kanazawa worth the detour or should we put those two nights into Kyoto?", "Marta", "14 replies · 2 hours ago", "Routes"),
        ("Kurokawa Onsen in January with a tattoo", "The ryokan we like says the shared bath is fine for tattooed guests but the public one is not. Has anyone stayed somewhere with a private bath that still feels like a proper onsen town?", "Jonas", "9 replies · yesterday", "Onsen"),
        ("A rainy morning in Kyoto: which kissaten?", "I have three hours before a tea ceremony in Gion. I would rather sit in one old coffee shop than see two temples in the rain. Preferably somewhere with a clock in the window and no music.", "Alice", "21 replies · 2 days ago", "Food"),
        ("Kamikochi in early June — is the valley walk enough?", "We are not hut people. Is the flat valley walk plus the Taisho pond worth an overnight, or should we save the day for the Alps route? Coming from Matsumoto.", "Ben", "7 replies · 3 days ago", "Hiking"),
        ("Tokyo or Osaka first with a four-year-old?", "Arriving from London, jet-lagged, with a child who loves trains and has never been on a bullet train. I am tempted by Osaka first because it is smaller, but Tokyo's train museum might be the whole trip.", "Priya", "12 replies · 4 days ago", "With kids"),
        ("One night in Fukuoka: yatai or a proper restaurant?", "Solo, arriving at 6pm, leaving at noon. I want one memorable meal and a walk. Is the yatai scene worth the queue, or should I book a counter somewhere?", "Daniel", "18 replies · 5 days ago", "Food"),
        ("Solo female, first time, late November — where would you stay?", "Kyoto for four nights, Tokyo for three. I am comfortable eating alone but less comfortable with shared bathrooms. Any neighbourhoods that feel social without being a hostel?", "Sofia", "16 replies · 1 week ago", "Solo"),
        ("Photographing the Sanriku coast without a car", "I am travelling by train and want to spend two nights around Ishinomaki and Kesennuma. Is the local line reliable enough for a dawn shoot, or should I base myself in one place?", "Ren", "6 replies · 1 week ago", "Photography"),
    ]
    thread_html = "".join(f"""
      <article class="thread" data-reveal>
        <span class="thread__avatar">{esc(author[:2].upper())}</span>
        <div>
          <h3>{esc(title)}</h3>
          <p>{esc(excerpt)}</p>
        </div>
        <span class="thread__meta"><span>{esc(replies)}</span><br>{esc(category)}</span>
      </article>""" for title, excerpt, author, replies, category in threads)
    categories = ["Before you go", "Routes", "Food", "Onsen & ryokan", "Hiking", "With kids", "Solo", "Photography", "Trip reports"]
    body = f"""
    <section class="hub-hero">
      <div class="hub-hero__inner container container--wide">
        {crumbs([("Home", "index.html"), ("Forum", None)])}
        <h1 style="margin-top:22px;">A quiet room <em>full of good questions.</em></h1>
        <div class="hub-hero__lead">
          <p>A forum for the questions that are too specific for a guidebook and too small for a tour operator. No engagement metrics, no ranking algorithm, no one selling you a pocket Wi-Fi.</p>
          <span class="mono">Sample threads<br>No accounts in this demo<br>Moderated by the studio<br>Be useful, be kind</span>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="article-layout">
          <div>
            {section_head("The room", "Recent threads.", "A sample of the kind of conversation we want to host. In this portfolio demo the threads are illustrative and posting is disabled.", "8 threads · sample content")}
            <div class="thread-list section-body mt-2">{thread_html}</div>
            <p class="demo-note"><strong>Demo forum.</strong> These threads are sample editorial content, not real user posts. A production version would need accounts, moderation, spam controls and a database.</p>
          </div>
          <aside class="article-aside">
            <h2>Categories</h2>
            <div class="side-links">
              {''.join(f'<a href="#forum">{esc(c)}<span>{i + 1:02d}</span></a>' for i, c in enumerate(categories))}
            </div>
            <h2 style="margin-top:26px;">House rules</h2>
            <p>Be specific. Say where you have already looked. No trip-shaming, no unsolicited DMs, no affiliate links. If a question is about safety, answer with the official source.</p>
            <a href="contacto.html">Ask the studio privately {svg_north_east()}</a>
          </aside>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        "The forum — questions, routes and small discoveries | Kuroki Tours",
        "A quiet forum for specific Japan travel questions: routes, onsen, food, hiking, solo travel and travelling with children.",
        body,
        og_image="assets/img/chubu-takayama-1600.jpg",
    )
    write("forum.html", html_doc)


def build_newsletter_page() -> None:
    issues = [
        ("Postcard 024", "December 2026", "The year closes quietly: Kyoto in the cold, Hokkaido under snow, and a crab dinner worth the train."),
        ("Postcard 023", "November 2026", "Autumn colour moves south; a quiet temple in Nara and the last of the persimmons."),
        ("Postcard 022", "October 2026", "The best month: larches in Kamikochi, a ryokan with one room and a very long lunch."),
        ("Postcard 021", "September 2026", "Daisetsuzan turns first. Notes on hiking early, plus a ferry timetable that rewards patience."),
        ("Postcard 020", "August 2026", "Festival season without the crush: three smaller matsuri and where to stand."),
        ("Postcard 019", "July 2026", "Lavender, long light and a Hokkaido road trip that does not require a spreadsheet."),
    ]
    rows = "".join(f"""
      <article class="news-row">
        <span class="news-row__date">{esc(num)} · {esc(date)}</span>
        <span><h2>{esc(text.split(':')[0])}</h2><p>{esc(text)}</p></span>
        <span class="news-row__tag">Archive</span>
      </article>""" for num, date, text in issues)
    body = f"""
    <section class="hub-hero">
      <div class="hub-hero__inner container container--wide">
        {crumbs([("Home", "index.html"), ("Postcards", None)])}
        <h1 style="margin-top:22px;">One letter, <em>once a month.</em></h1>
        <div class="hub-hero__lead">
          <p>A place, a meal and one practical note, written by the studio. No countdown timers, no discount codes, no affiliate links dressed up as recommendations.</p>
          <span class="mono">Monthly<br>~1,200 words<br>Unsubscribe anytime<br>Sample archive below</span>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="newsletter-band">
          <div><span class="eyebrow eyebrow--plain" style="color:var(--season-accent-soft);">Join the list</span><h2 style="margin-top:14px;">Postcards from Japan.</h2><p>This demo stores your email in your own browser only — nothing is sent to a server. In a live version, this would be a double opt-in list.</p></div>
          <form class="newsletter-form" data-newsletter novalidate>
            <label for="newsletter-page-email">Email address</label>
            <div class="newsletter-form__row">
              <input id="newsletter-page-email" type="email" name="email" placeholder="you@example.com" required>
              <button class="btn btn--light" type="submit">Join the list {svg_arrow()}</button>
            </div>
            <p class="newsletter-form__status" data-newsletter-status role="status"></p>
          </form>
        </div>
      </div>
    </section>

    <section class="section section--white">
      <div class="container">
        {section_head("The archive", "Six recent postcards.", "A sample of what arrives. The full archive would live here in a production build; this demo shows the shape of it.", "2026")}
        <div class="news-list section-body mt-3">{rows}</div>
        <p class="demo-note"><strong>Demo newsletter.</strong> Email addresses entered in this demo are saved to localStorage on this device only. Nothing is transmitted.</p>
      </div>
    </section>
"""
    html_doc = page(
        "Postcards — a monthly letter from Japan | Kuroki Tours",
        "A monthly letter from the Kuroki studio: one place, one meal and one practical note. Read the sample archive.",
        body,
        og_image="assets/img/season-autumn-1600.jpg",
    )
    write("newsletter.html", html_doc)


def build_sumo() -> None:
    wrestlers = [
        ("Kurogane", "Yokozuna", 14), ("Hoshizakura", "Yokozuna", 13),
        ("Takanami", "Ozeki", 11), ("Onikaze", "Ozeki", 10),
        ("Shirayuki", "Sekiwake", 9), ("Ryujin", "Sekiwake", 8),
        ("Komainu", "Maegashira", 8), ("Yamabiko", "Maegashira", 7),
        ("Aobane", "Maegashira", 6), ("Kintsugi", "Maegashira", 5),
    ]
    def rank_options(ranks: tuple[str, ...]) -> str:
        return "".join(
            f'<option value="{esc(name)}">{esc(name)} — {esc(rank)}</option>'
            for name, rank, _ in wrestlers if rank in ranks
        )
    leaderboard = [("Mika S.", "Tohoku", 47), ("Daniel R.", "Seattle", 44), ("Priya K.", "London", 42), ("Jonas B.", "Berlin", 39), ("Sofia M.", "Lisbon", 36)]
    board = "".join(f"<li><span>{i:02d}</span><strong>{esc(name)}</strong><span>{esc(city)}</span><span>{score} pts</span></li>" for i, (name, city, score) in enumerate(leaderboard, 1))
    body = f"""
    <section class="hub-hero">
      <div class="hub-hero__lead" style="display:none;"></div>
      <div class="hub-hero__inner container container--wide">
        {crumbs([("Home", "index.html"), ("Sumo game", None)])}
        <h1 style="margin-top:22px;">Pick five. <em>Survive the basho.</em></h1>
        <div class="hub-hero__lead">
          <p>A small, unofficial sumo prediction game for people who like the sport and do not need another fantasy league. Pick one wrestler per rank, score their wins, talk about it in the forum. This is a demo, not a betting product.</p>
          <span class="mono">15 days<br>5 picks<br>Demo data<br>No money involved</span>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="article-layout">
          <div>
            <div class="sumo-game" data-sumo-game>
              <span class="eyebrow">The card</span>
              <h2 style="margin:12px 0 6px;">Build your five.</h2>
              <p class="muted" style="max-width:60ch;color:var(--muted);font-size:0.9rem;line-height:1.6;">One pick from each rank group. Scores are based on wins in the demo tournament; ties are broken by the rank of your lowest pick.</p>
              <form class="sumo-form" data-sumo-form>
                <label>Yokozuna<select name="yokozuna" required>{rank_options(("Yokozuna",))}</select></label>
                <label>Ozeki<select name="ozeki" required>{rank_options(("Ozeki",))}</select></label>
                <label>Sekiwake<select name="sekiwake" required>{rank_options(("Sekiwake",))}</select></label>
                <label>Maegashira A<select name="mae-a" required>{rank_options(("Maegashira",))}</select></label>
                <label>Maegashira B<select name="mae-b" required>{rank_options(("Maegashira",))}</select></label>
                <button class="btn btn--red" type="submit">Submit the card {svg_arrow()}</button>
              </form>
              <div class="sumo-result" data-sumo-result hidden></div>
              <p class="demo-note"><strong>Demo game.</strong> Wrestlers and scores are fictional. There is no database, no entry fee and no real tournament feed. The form stores your pick in this browser only.</p>
            </div>
          </div>
          <aside class="article-aside">
            <h2>This basho's leaders</h2>
            <ol class="sumo-board">{board}</ol>
            <h2 style="margin-top:26px;">House rules</h2>
            <p>One card per person. No changes after day one. Banter is welcome; abuse is not. If you know the result before the rest of us, keep it to yourself.</p>
            <a href="forum.html">Discuss the basho {svg_north_east()}</a>
          </aside>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        "The Sumo Game — unofficial basho picks | Kuroki Tours",
        "A small unofficial sumo prediction game: pick five wrestlers, follow the basho, compare your card with the studio. Demo only.",
        body,
        og_image="assets/img/kanto-tokyo-1600.jpg",
    )
    write("sumo.html", html_doc)


def build_advertise() -> None:
    body = f"""
    <section class="hub-hero">
      <div class="hub-hero__inner container container--wide">
        {crumbs([("Home", "index.html"), ("Advertise", None)])}
        <h1 style="margin-top:22px;">A small audience, <em>carefully kept.</em></h1>
        <div class="hub-hero__lead">
          <p>Kuroki is read by people planning one careful trip, not by people scrolling for a deal. We work with a handful of partners a year, always labelled, never allowed to change a ranking.</p>
          <span class="mono">No paid rankings<br>No affiliate links<br>Label everything<br>Demo media kit</span>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="prose" data-reveal>
          <h2>What we make</h2>
          <p>Nine regional field-guide hubs, 209 mapped destinations, 69 full destination guides, ten interest pages and twelve editorial series. The audience is small, international and unusually likely to book a ryokan rather than a tour bus.</p>
          <h2>Formats</h2>
          <ul>
            <li><strong>Sponsored field note.</strong> A clearly labelled story written by the studio, with a partner we have actually used. No copy approval on the editorial, only on the facts.</li>
            <li><strong>Seasonal placement.</strong> A single card in the seasonal guide or postcard, marked as sponsored. Maximum one partner per season.</li>
            <li><strong>Newsletter.</strong> One sponsor per issue, a short note in the studio's voice. No tracking pixels in this demo.</li>
            <li><strong>Not for sale.</strong> Rankings, destination inclusion, review scores and the map order.</li>
          </ul>
          <h2>What we need from you</h2>
          <p>A real place, a real price and a person who answers email. We will visit, photograph and write the piece ourselves. If it is not good enough to run without the sponsorship label, it does not run.</p>
          <h2>Talk to us</h2>
          <p>Write to <a href="mailto:hello@kurokitours.com">hello@kurokitours.com</a> with the season, the format and a link. This is a portfolio demo, so there is no live rate card; the numbers above are illustrative.</p>
        </div>
        <p class="demo-note"><strong>Demo page.</strong> Kuroki Tours is a concept project. No advertising is being sold and the audience figures are not real.</p>
      </div>
    </section>
"""
    html_doc = page(
        "Advertise — a small, careful audience | Kuroki Tours",
        "Work with Kuroki Tours: labelled sponsored field notes, seasonal placements and newsletter support, with no paid rankings.",
        body,
        og_image="assets/img/kyoto-lane-1600.jpg",
    )
    write("advertise.html", html_doc)


def build_privacy() -> None:
    body = f"""
    <section class="article-hero">
      <div class="container">
        {crumbs([("Home", "index.html"), ("Privacy &amp; terms", None)])}
        <div class="article-hero__meta" style="margin-top:20px;"><span>Last updated 2026.12</span><span>Plain language</span></div>
        <h1>Privacy, terms and the honest small print.</h1>
        <p class="article-hero__standfirst">This is a portfolio project, not a live booking service. Here is exactly what the site does with your data, what it does not do, and where the limits are.</p>
      </div>
    </section>
    <section class="article-body">
      <div class="container">
        <div class="prose" data-reveal>
          <h2>What this site is</h2>
          <p>Kuroki Tours is a concept travel website built to demonstrate editorial design and front-end development. Prices, reviews, availability and operational details are illustrative. Nothing on the site is a live offer, and no booking can be completed.</p>
          <h2>What we collect</h2>
          <p>This static demo has no server and no analytics. If you use the newsletter form, the email address is stored in your own browser's localStorage. It is never transmitted. If you use the admin demo, changes are also stored in localStorage on this device.</p>
          <h2>Cookies and local storage</h2>
          <p>No cookies are set by the site. localStorage is used for the season/year setting, saved places, newsletter demo state, review content and admin settings. You can clear it at any time in your browser settings, or with the reset control in the admin demo.</p>
          <h2>Maps and external services</h2>
          <p>Map tiles are loaded from OpenStreetMap. That request shares your IP address with the tile server and is subject to the OpenStreetMap Foundation's policies. The map also links out to Google Maps for transport hand-offs. Fonts, scripts and images are served locally; there are no third-party analytics or advertising scripts.</p>
          <h2>Email</h2>
          <p>Links to hello@kurokitours.com open your own mail client. This demo does not run a mail server. Do not send sensitive personal data to a concept address.</p>
          <h2>Reviews and content</h2>
          <p>Reviews shown on the site are sample editorial content created for this project. They are labelled as such and are not verified customer testimonials. Destination descriptions are editorial summaries, not live safety or access advice.</p>
          <h2>Intellectual property</h2>
          <p>The Kuroki name, wordmark and site design are part of this portfolio project. Photography is credited on the <a href="credits.html">credits page</a> and remains the property of its respective creators. Map data is © OpenStreetMap contributors, available under the ODbL.</p>
          <h2>Terms of use</h2>
          <p>Use the site for personal reference. Do not present the sample reviews, prices or availability as real. If you reuse text or images, follow the licence of the original work. The site is provided as-is, without warranty, and is not a substitute for official travel, safety or immigration advice.</p>
          <h2>Contact</h2>
          <p>Questions about this demo: <a href="mailto:hello@kurokitours.com">hello@kurokitours.com</a>. Questions about a real trip: we are not taking bookings, but the contact page explains how the concept would work.</p>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        "Privacy & terms | Kuroki Tours",
        "Privacy, terms and limitations for the Kuroki Tours portfolio project: no analytics, no cookies, local-only demo data and credited photography.",
        body,
    )
    write("privacy.html", html_doc)


def build_careers() -> None:
    roles = [
        ("Japan editor", "Tokyo / remote", "Part-time, 2 days a week", "You know the difference between a good temple and a famous one, and you can write a sentence that does not sound like a press release."),
        ("Route designer", "Kyoto / remote", "Contract, project-based", "You think in days, trains and weather windows. You have planned a trip you would actually take, and you can explain why it works."),
        ("Photographer", "Nationwide", "Freelance, per assignment", "You shoot places as they are, not as a tourism board would like them. You are comfortable with early starts, rain and permission forms."),
    ]
    cards = "".join(f"""
      <article class="plan-card">
        <span class="plan-card__num">FUTURE OPENING · DEMO</span>
        <h2>{esc(title)}</h2>
        <p>{esc(desc)}</p>
        <span class="plan-card__go"><span>{esc(location)} · {esc(kind)}</span></span>
      </article>""" for title, location, kind, desc in roles)
    body = f"""
    <section class="hub-hero">
      <div class="hub-hero__inner container container--wide">
        {crumbs([("Home", "index.html"), ("Careers", None)])}
        <h1 style="margin-top:22px;">A small studio, <em>deliberately small.</em></h1>
        <div class="hub-hero__lead">
          <p>Kuroki is built by a handful of people who would rather make one good guide than ten average ones. We are not currently hiring, but this is the kind of team we would build next.</p>
          <span class="mono">No live vacancies<br>Portfolio demo<br>Remote-friendly<br>Fair pay, stated</span>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container container--wide">
        {section_head("The work", "What we would hire for.", "Roles are illustrative for this portfolio project. There are no live vacancies and no application process.", "Three future roles")}
        <div class="plan-grid section-body mt-3">{cards}</div>
        <p class="demo-note"><strong>Demo careers page.</strong> These are not real job openings. They show how the studio would describe its work, pay and expectations.</p>
      </div>
    </section>

    <section class="section section--paper-2">
      <div class="container">
        <div class="prose" data-reveal>
          <h2>How we work</h2>
          <ul>
            <li>One route at a time. No content quotas, no publish-or-perish calendar.</li>
            <li>Pay is stated in the brief and paid on time. No exposure bucks.</li>
            <li>Travel is slow enough to notice things. One place a day is a good day.</li>
            <li>Everyone edits. The person who wrote it is not the only person who reads it.</li>
          </ul>
          <p>If you want to show us something, send a link rather than a CV: a route you planned, a guide you wrote, a photograph you are proud of. We read everything, even when we are not hiring.</p>
          <p><a href="mailto:hello@kurokitours.com">hello@kurokitours.com</a></p>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        "Careers — the kind of studio we are building | Kuroki Tours",
        "Kuroki Tours is a small concept studio. There are no live vacancies; this page shows the roles, pay and working style we would build around.",
        body,
        og_image="assets/img/chubu-takayama-1600.jpg",
    )
    write("careers.html", html_doc)


def build_credits() -> None:
    from urllib.parse import quote
    unsplash = json.loads((ROOT / "tools" / "photo-manifest.json").read_text(encoding="utf-8"))
    regional = json.loads((ROOT / "tools" / "regional-photo-manifest.json").read_text(encoding="utf-8"))
    guides = json.loads((ROOT / "tools" / "guide-photo-manifest.json").read_text(encoding="utf-8"))
    unsplash_rows = "".join(
        f'<li><strong>{esc(item["slug"])}</strong> — {esc(item["alt"])}. <a href="{esc(item["source"])}" rel="noopener" target="_blank">Unsplash</a>.</li>'
        for item in unsplash
    )
    regional_rows = "".join(
        f'<li><strong>{esc(item["slug"])}</strong> — {esc(item["alt"])}. <a href="https://commons.wikimedia.org/wiki/{quote(item["title"])}" rel="noopener" target="_blank">{esc(item["title"])}</a> · Wikimedia Commons; author and licence are listed on the file page.</li>'
        for item in regional
    )
    guide_rows = "".join(
        f'<li><strong>{esc(item["slug"])}</strong> — {esc(item["alt"])}. <a href="https://commons.wikimedia.org/wiki/{quote(item["title"])}" rel="noopener" target="_blank">{esc(item["title"])}</a> · Wikimedia Commons; author and licence are listed on the file page.</li>'
        for item in guides
    )
    body = f"""
    <section class="article-hero">
      <div class="container">
        {crumbs([("Home", "index.html"), ("Credits", None)])}
        <div class="article-hero__meta" style="margin-top:20px;"><span>Photography</span><span>Type</span><span>Code</span><span>Map data</span></div>
        <h1>Credits, licences and borrowed shoulders.</h1>
        <p class="article-hero__standfirst">A portfolio site is a collage of other people's work. Here is what we used, where it came from, and how to check the licence.</p>
      </div>
    </section>
    <section class="article-body">
      <div class="container">
        <div class="prose" data-reveal>
          <h2>Photography — Unsplash</h2>
          <p>{len(unsplash)} photographs were downloaded from Unsplash and optimised locally. They are used under the Unsplash License; see each source page for the photographer and current terms.</p>
          <ul>{unsplash_rows}</ul>
          <h2>Photography — Wikimedia Commons</h2>
          <p>{len(regional)} regional and seasonal photographs were downloaded from Wikimedia Commons for the expanded atlas. Each file page lists the author, licence and any conditions. If you reuse these images, follow the licence on the file page, not this summary.</p>
          <ul>{regional_rows}</ul>
          <h3>Destination guides</h3>
          <p>{len(guides)} additional photographs give the priority guide pages their own images. All 69 priority guides now resolve to a distinct file rather than sharing a regional banner. The same licence note applies.</p>
          <ul>{guide_rows}</ul>
          <h2>Typography</h2>
          <ul>
            <li><strong>Fraunces</strong> — Undercase Type, SIL Open Font License 1.1. Variable and italic files bundled locally and in the Figma delivery folder.</li>
            <li><strong>Plus Jakarta Sans</strong> — Tokotype, SIL Open Font License 1.1. Variable file bundled locally.</li>
            <li><strong>IBM Plex Mono</strong> — IBM, SIL Open Font License 1.1. Used for labels and metadata.</li>
          </ul>
          <h2>Icons</h2>
          <p>The interface icons are from the Solar icon set, accessed via Iconify. Brand marks, map pins and the wordmark are original SVG drawings created for this project. Brand files live in <code>site/assets/brand/</code>.</p>
          <h2>Code and libraries</h2>
          <ul>
            <li><strong>Leaflet 1.9.4</strong> — BSD-2-Clause. Local vendor copy.</li>
            <li><strong>Leaflet.markercluster 1.5.3</strong> — MIT. Local vendor copy.</li>
            <li><strong>GSAP 3.12.5 + ScrollTrigger</strong> — GreenSock standard licence. Local vendor copy; no charge for this non-commercial portfolio use.</li>
            <li><strong>Lenis 1.1.14</strong> — MIT. Local vendor copy.</li>
            <li>All other HTML, CSS and JavaScript was written for this project.</li>
          </ul>
          <h2>Map data and geocoding</h2>
          <p>Map tiles and data are © OpenStreetMap contributors, available under the Open Database Licence. Tile requests need an internet connection; all other assets are local. Destination coordinates were geocoded at build time with Photon and manually corrected where needed. Positions are approximate and should not be used for navigation.</p>
          <h2>Editorial content</h2>
          <p>Destination descriptions, journal pieces, news pages and reviews were written for this portfolio project. Reviews are sample content and are labelled as such. The site is not affiliated with any tourism board, railway company, ryokan or sumo association.</p>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        "Credits — photography, fonts, code and map data | Kuroki Tours",
        "Photography, typography, icon, library and map-data credits for the Kuroki Tours portfolio project.",
        body,
    )
    write("credits.html", html_doc)


def build_404() -> None:
    body = f"""
    <section class="hub-hero" style="min-height:72svh;display:flex;align-items:center;">
      <div class="hub-hero__inner container">
        <span class="eyebrow">404 · Off the map</span>
        <h1 style="margin-top:18px;">This path <em>does not exist.</em></h1>
        <div class="hub-hero__lead">
          <p>The page you asked for is not in the atlas. It may have moved, or it may never have been here. Either way, the country is still open.</p>
          <span class="mono">Try one of these<br>Destinations<br>Experiences<br>The map</span>
        </div>
        <div class="hero__actions" style="margin-top:26px;">
          <a class="btn btn--red" href="destinations.html">Open the atlas {svg_arrow()}</a>
          <a class="btn btn--ghost-light" href="index.html">Back home</a>
          <a class="btn btn--ghost-light" href="mapa.html">The map {svg_pin()}</a>
        </div>
      </div>
    </section>
"""
    html_doc = page(
        "Page not found — Kuroki Tours",
        "This page is not in the Kuroki atlas. Return to the destinations, the map or the home page.",
        body,
    )
    write("404.html", html_doc)


def build_map_page() -> None:
    cat_labels = [("all", "All places"), ("nature", "Nature"), ("culture", "Culture"), ("food", "Food"), ("onsen", "Onsen"), ("city", "City")]
    chips = "".join(
        f'<button class="atlas-chip{" is-active" if key == "all" else ""}" type="button" data-map-cat="{key}" aria-pressed="{"true" if key == "all" else "false"}">{label}</button>'
        for key, label in cat_labels
    )
    region_options = '<option value="all">All nine regions</option>' + "".join(
        f'<option value="{r["id"]}">{esc(r["name"])} ({r["count"]})</option>' for r in REGIONS
    )
    body = f"""
    <section class="hub-hero map-hero">
      <div class="hub-hero__inner container container--wide">
        {crumbs([("Home", "index.html"), ("The map", None)])}
        <h1 style="margin-top:22px;">Every pin <em>has a reason.</em></h1>
        <div class="hub-hero__lead">
          <p>Two hundred and nine places, from the Okhotsk coast to the Yaeyama islands. Filter by region or mood, search for a name, then hand the last mile to Google Maps. Positions are approximate; the notes are not.</p>
          <span class="mono">209 places<br>9 regions<br>69 field guides<br>OpenStreetMap tiles</span>
        </div>
        <div class="hero__actions" style="margin-top:26px;">
          <a class="btn btn--red" href="destinations.html">Browse the atlas {svg_arrow()}</a>
          <a class="btn btn--ghost-light" href="pacotes.html">See the routes</a>
        </div>
      </div>
    </section>

    <section class="map-app" aria-label="Interactive map of Japan">
      <div class="map-app__inner">
        <aside class="map-panel" aria-label="Map filters and places">
          <div class="map-panel__head">
            <span class="eyebrow">The atlas</span>
            <h2>209 places. One map.</h2>
            <p>Search, filter, then open a pin. Each place links to its field guide or a transport hand-off.</p>
          </div>
          <div class="map-panel__filters">
            <label class="atlas-search">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
              <input type="search" placeholder="Search 209 places…" aria-label="Search the map" data-map-search>
            </label>
            <select class="atlas-select" data-map-region aria-label="Filter by region">{region_options}</select>
            <div class="atlas-chips" role="group" aria-label="Filter by category">{chips}</div>
          </div>
          <div class="map-panel__meta">
            <span class="mono" data-map-count>209 places</span>
            <span class="mono">Map data © OpenStreetMap</span>
          </div>
          <div class="map-panel__list" data-map-list></div>
        </aside>
        <div class="map-stage">
          <div id="atlas-map" class="map-stage__canvas" data-map="all"></div>
          <div class="map-stage__legend" aria-hidden="true">
            <span><i class="map-pin map-pin--nature"></i>Nature</span>
            <span><i class="map-pin map-pin--culture"></i>Culture</span>
            <span><i class="map-pin map-pin--food"></i>Food</span>
            <span><i class="map-pin map-pin--onsen"></i>Onsen</span>
            <span><i class="map-pin map-pin--city"></i>City</span>
          </div>
          <p class="map-stage__note">Clustered for legibility. Zoom in to separate nearby places. Positions are approximate and not for navigation.</p>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="map-how">
          <div>
            <span class="eyebrow">01 / Find</span>
            <h2>Start with a region, or a mood.</h2>
            <p>The atlas is ordered by region and tagged by interest. If you know you want onsen, filter for onsen. If you know you are going to Kyushu, filter for Kyushu. If you know nothing yet, search for a place you have heard of and follow the nearby guides.</p>
          </div>
          <div>
            <span class="eyebrow">02 / Read</span>
            <h2>The note is the point.</h2>
            <p>A pin without a reason is just a dot. Every place has a short editorial note, a suggested stay and the interest it belongs to. Sixty-nine have full field guides with a day plan, practical notes and nearby places.</p>
          </div>
          <div>
            <span class="eyebrow">03 / Move</span>
            <h2>Hand off the last mile.</h2>
            <p>Open a pin and choose transit, driving or walking in Google Maps. We do not pretend to know the bus timetable; we give you the exact coordinates and let the operator tell you the rest. Always check the last bus before you set out.</p>
          </div>
        </div>
        <div class="newsletter-band mt-3">
          <div><span class="eyebrow eyebrow--plain" style="color:var(--season-accent-soft);">Custom route</span><h2 style="margin-top:14px;">Turn the map into a trip.</h2><p>Send us the places you have saved and the dates you have. We will tell you what fits, what does not, and which train to take.</p></div>
          <div style="display:grid;gap:10px;"><a class="btn btn--red" href="contacto.html">Ask the studio {svg_arrow()}</a><a class="btn btn--ghost-light" href="plan-itineraries.html">Sample itineraries</a></div>
        </div>
      </div>
    </section>

    <dialog class="transport-dialog" id="transport-dialog" data-transport-dialog aria-labelledby="transport-title">
      <div class="transport-dialog__head">
        <span class="mono">Transport hand-off</span>
        <button class="transport-dialog__close" type="button" data-modal-close aria-label="Close transport options">×</button>
      </div>
      <h2 id="transport-title" data-transport-name>Getting there</h2>
      <p class="transport-dialog__coords" data-transport-coords></p>
      <p>These links open Google Maps with the approximate pin. Check the last train or bus before you commit to a late dinner.</p>
      <div class="transport-dialog__actions">
        <a class="btn btn--red btn--small" data-transport-transit href="#" target="_blank" rel="noopener">Transit {svg_arrow()}</a>
        <a class="btn btn--ghost btn--small" data-transport-driving href="#" target="_blank" rel="noopener">Driving</a>
        <a class="btn btn--ghost btn--small" data-transport-search href="#" target="_blank" rel="noopener">Open in Maps</a>
      </div>
    </dialog>
"""
    html_doc = page(
        "The map — 209 places across Japan | Kuroki Tours",
        "An interactive map of all 209 Kuroki destinations across nine Japanese regions. Search, filter by region or interest, read the note and hand off transport to Google Maps.",
        body,
        active="map",
        og_image="assets/img/kanto-tokyo-1600.jpg",
        css=["assets/vendor/leaflet.css", "assets/vendor/MarkerCluster.css", "assets/vendor/MarkerCluster.Default.css"],
        map=True,
        atlas=True,
        body_class="map-page",
        preload_image="assets/img/kanto-tokyo-1600.jpg",
    )
    write("mapa.html", html_doc)


def build_community() -> None:
    build_forum()
    build_newsletter_page()
    build_sumo()
    build_advertise()
    build_privacy()
    build_careers()
    build_credits()
    build_404()


# --------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------
def main() -> None:
    build_home()
    build_destinations_index()
    for region in REGIONS:
        build_region(region)
    guides = [d for d in DESTINATIONS if d["page"]]
    for destination in guides:
        build_destination(destination)
    build_interests_index()
    for iid in INTEREST_PAGES:
        build_interest(iid)
    build_plan_index()
    for key in PLAN_ORDER:
        build_plan(key)
    build_journal_index()
    for series in JOURNAL:
        build_series(series)
    build_news_index()
    for item in NEWS:
        build_news_page(item)
    build_seasonal()
    build_map_page()
    build_community()
    print(f"Built home, {len(REGIONS)} regions, {len(guides)} destination guides, "
          f"{len(INTEREST_PAGES)} interests, {len(PLAN_ORDER)} plan pages, "
          f"{len(JOURNAL)} series, {len(NEWS)} news pages and community pages.")


if __name__ == "__main__":
    main()
