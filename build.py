"""Sidgenerator för proptechguiden.se.

Renderar allt som ska hänga ihop med katalogdatat och målgruppsindelningen:

    directory.html            leverantörskatalog, sorterad på tier
    leverantor/<slug>.html    profilsida per leverantör
    kategori/<slug>.html      indexerbar sida per kategori
    fastighetsagare.html      segmenthubb
    forvaltare.html           segmenthubb
    brf.html                  segmenthubb
    verktyg.html              kalkylatoröversikt
    guider.html               guidehubb med sponsorplatser
    for-leverantorer.html     säljsida för de tre intäktsströmmarna
    sitemap.xml

Kör:  python build.py
"""
import html as _html
import json
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

import site_template as T

ROOT = Path(__file__).parent
STATIC = ROOT / "static"
DATA = ROOT / "data"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def write(path, html):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")
    print(f"  {path.relative_to(ROOT)}")


def tier_rank(company):
    return T.TIERS.get(company.get("tier", "free"), T.TIERS["free"])["rank"]


def _domain(url):
    return urlparse(url).netloc.lower().removeprefix("www.")


def validate_companies(companies):
    """Vägra bygga när en betald placering saknar underlag.

    En partner- eller verifierad-märkning är ett publikt påstående om en
    kommersiell relation, och receives_leads skickar besökarnas personuppgifter
    till en extern mottagare. Båda har publicerats utan täckning tidigare, så
    bygget stoppas hellre än att felet når produktion.
    """
    errors = []
    for c in companies:
        # Ingen betald nivå utan ett avtal som ägaren bekräftat. Fältet sätts bara
        # av ägaren, aldrig av en agent. En agent lade tidigare in sex "partners"
        # utan avtal, och märkning, profilsidor och leadutskick följde av det.
        if c.get("tier", "free") != "free" and c.get("agreement_signed") is not True:
            errors.append(
                f"{c['name']}: tier '{c.get('tier')}' kräver \"agreement_signed\": true. "
                f"Sätt det först när ett signerat avtal finns, annars tier \"free\".")
        if c.get("tier", "free") == "free":
            if c.get("receives_leads"):
                errors.append(f"{c['name']}: receives_leads kräver tier partner/verifierad")
            continue

        name = c["name"]
        if not c.get("url", "").startswith("http"):
            errors.append(f"{name}: betald placering kräver en webbadress")

        if not c.get("receives_leads"):
            continue

        email = c.get("contact_email", "")
        if "@" not in email:
            errors.append(
                f"{name}: receives_leads är på men contact_email saknas — "
                f"leaddata skulle skickas ingenstans")
            continue

        mail_domain = email.split("@")[-1].lower()
        site_domain = _domain(c.get("url", ""))
        if site_domain and mail_domain != site_domain and not c.get("contact_email_verified"):
            errors.append(
                f"{name}: contact_email ligger på {mail_domain} men webbplatsen på "
                f"{site_domain}. Bekräfta att adressen stämmer och sätt "
                f'"contact_email_verified": true på posten.')

    if errors:
        print("\nBygget stoppat — katalogen har poster utan täckning:\n", file=sys.stderr)
        for e in errors:
            print(f"  • {e}", file=sys.stderr)
        print("\nRätta data/companies.json och kör om.\n", file=sys.stderr)
        raise SystemExit(1)


def sort_companies(companies):
    """Partners först, sedan verifierade, sedan övriga i bokstavsordning.

    Det är själva produkten i intäktsström 1: en betald placering syns överst
    i både katalogen och varje kategorilistning.
    """
    return sorted(companies, key=lambda c: (tier_rank(c), c["name"].lower()))


# --------------------------------------------------------------------------
# Komponenter
# --------------------------------------------------------------------------

def tier_badge(company):
    tier = T.TIERS.get(company.get("tier", "free"), T.TIERS["free"])
    if not tier["label"]:
        return ""
    return (f'<span class="text-xs font-bold px-2 py-0.5 rounded-full border {tier["badge"]}">'
            f'{tier["label"]}</span>')


def company_link(company):
    """Betalande nivåer får följbar länk, gratisposter får nofollow.

    Länkvärdet är en del av det partners betalar för, och att dela ut det
    gratis till 100+ poster urholkar både produkten och sajtens egen profil.
    """
    url = company.get("url") or ""
    if not url.startswith("http"):
        return ""
    tier = T.TIERS.get(company.get("tier", "free"), T.TIERS["free"])
    rel = "noopener noreferrer" if tier["dofollow"] else "nofollow noopener noreferrer"
    return (f'<a href="{url}" target="_blank" rel="{rel}" '
            f'class="inline-flex items-center text-sm font-bold text-slate-900 hover:text-sky-600">'
            f'Besök hemsida →</a>')


def company_card(company):
    partner = company.get("tier") == "partner"
    ring = ("border-amber-200 ring-1 ring-amber-100" if partner
            else "border-slate-100")
    profile = ""
    if company.get("tier") in ("partner", "verifierad"):
        profile = (f'<a href="/leverantor/{company["slug"]}" '
                   f'class="text-sm font-bold text-sky-600 hover:underline">Läs mer</a>')
    return f"""
<div class="company-card bg-white rounded-2xl p-6 shadow-sm border {ring} hover:shadow-md transition-shadow flex flex-col"
     data-category="{company['category']}" data-segments="{' '.join(company.get('segments', []))}"
     data-tier="{company.get('tier', 'free')}" data-name="{company['name'].lower()}">
  <div class="flex items-start justify-between gap-2 mb-2">
    <h3 class="text-xl font-bold text-slate-900">{company['name']}</h3>
    {tier_badge(company)}
  </div>
  <p class="text-sm font-semibold text-sky-600 mb-3">{T.CATEGORY_LABELS.get(company['category'], company['category'])}</p>
  <p class="text-slate-600 text-sm mb-6 flex-grow">{company['description']}</p>
  <div class="flex items-center gap-4">{company_link(company)}{profile}</div>
</div>"""


def paid_companies(companies):
    """Bolag med betald nivå, alltså de som har en profilsida under /leverantor/."""
    return [c for c in sort_companies(companies)
            if c.get("tier") in ("partner", "verifierad") and c.get("slug")]


def partner_strip(companies, heading, segment=None, exclude=None, limit=6, note=True):
    """Kort med länk till partnerprofilerna.

    Profilsidorna är en del av vad partnern betalar för, men de nåddes bara från
    katalogsidan (position 60+). Länkar från startsida och målgruppshubbar ger
    dem inlänkar från sidor som faktiskt blir crawlade. Märks som betald
    placering, precis som i katalogen.
    """
    pool = [c for c in paid_companies(companies) if c["slug"] != exclude]
    if segment:
        pool = [c for c in pool if segment in c.get("segments", [])]
    pool = pool[:limit]
    if not pool:
        return ""
    cards = "".join(
        f'''<a href="/leverantor/{c['slug']}" class="group bg-white rounded-2xl border border-slate-200 p-6 hover:border-sky-300 hover:shadow-md transition">
  <div class="flex items-start justify-between gap-3 mb-1">
    <h3 class="font-bold text-lg group-hover:text-sky-600">{c['name']}</h3>{tier_badge(c)}
  </div>
  <p class="text-xs font-semibold text-sky-600 mb-2">{T.CATEGORY_LABELS.get(c['category'], c['category'])}</p>
  <p class="text-slate-500 text-sm">{_html.escape(c['description'][:130].rstrip())}{'…' if len(c['description']) > 130 else ''}</p>
</a>''' for c in pool)
    label = '<span class="text-xs text-slate-400">Betald placering</span>' if note else ""
    return f'''
<section class="max-w-6xl mx-auto px-6 py-10">
  <div class="flex items-center gap-3 mb-6">
    <h2 class="text-3xl font-extrabold tracking-tight">{heading}</h2>{label}
  </div>
  <div class="grid md:grid-cols-2 lg:grid-cols-3 gap-6">{cards}</div>
</section>'''


def cta_band(source, segment="", need="", heading="", text=""):
    heading = heading or "Vet du inte vilken leverantör som passar?"
    text = text or ("Beskriv ert behov en gång. Vi går igenom det och återkommer med "
                    "förslag på leverantörer som arbetar med er typ av fastighet och storlek.")
    return f"""
<section class="max-w-4xl mx-auto px-6 py-16">
  <div class="grid md:grid-cols-2 gap-10 items-start">
    <div>
      <h2 class="text-3xl font-extrabold tracking-tight mb-4">{heading}</h2>
      <p class="text-slate-600 text-lg mb-6">{text}</p>
      <ul class="space-y-3 text-slate-600">
        <li class="flex gap-3"><span class="text-emerald-600 font-bold">✓</span> Kostnadsfritt och utan köpkrav</li>
        <li class="flex gap-3"><span class="text-emerald-600 font-bold">✓</span> Vi är oberoende av leverantörerna</li>
        <li class="flex gap-3"><span class="text-emerald-600 font-bold">✓</span> Svar inom en arbetsdag</li>
      </ul>
    </div>
    <div>{T.lead_form(source, segment=segment, need=need)}</div>
  </div>
</section>"""


# --------------------------------------------------------------------------
# Katalog
# --------------------------------------------------------------------------

def build_directory(companies):
    ordered = sort_companies(companies)
    partners = [c for c in ordered if c.get("tier") == "partner"]

    category_options = "".join(
        f'<option value="{k}">{v}</option>' for k, v in T.CATEGORY_LABELS.items()
    )
    segment_options = "".join(
        f'<option value="{k}">{v["label"]}</option>' for k, v in T.SEGMENTS.items()
    )

    featured = ""
    if partners:
        featured = f"""
<section class="mb-12">
  <div class="flex items-center gap-3 mb-4">
    <h2 class="text-2xl font-extrabold tracking-tight">Utvalda partners</h2>
    <span class="text-xs text-slate-400">Betald placering</span>
  </div>
  <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
    {''.join(company_card(c) for c in partners)}
  </div>
</section>"""

    cards = "".join(company_card(c) for c in ordered)

    category_links = "".join(
        f'<a href="/kategori/{p["slug"]}" class="bg-white border border-slate-200 rounded-full '
        f'px-4 py-2 text-sm font-semibold hover:border-sky-300 hover:text-sky-600 transition">'
        f'{T.CATEGORY_LABELS[cat]}</a>'
        for cat, p in category_pages(companies).items())

    body = f"""
<main class="max-w-7xl mx-auto px-6 py-12 flex-grow w-full">
{T.breadcrumbs([("Hem", "/"), ("Leverantörer", "/directory")])}
<div class="text-center mb-10">
  <h1 class="text-4xl md:text-5xl font-extrabold mb-4 tracking-tight">Hitta rätt <span class="gradient-text">proptech</span>-leverantör</h1>
  <p class="text-xl text-slate-600 max-w-2xl mx-auto">{len(ordered)} bolag inom fastighetsteknik i Sverige. Filtrera på kategori och målgrupp.</p>
  <p class="text-sm text-slate-500 mt-3">Letar er BRF efter en <a href="/digital-trapphustavla-kalkylator" class="text-sky-600 hover:underline font-medium">digital trapphustavla för BRF</a>? Vi har jämfört tre lösningar med priser. &nbsp;·&nbsp; <a href="/for-leverantorer" class="text-amber-600 hover:underline font-medium">Bli partner – 990 kr/mån →</a></p>
</div>

<div class="bg-white p-5 rounded-2xl shadow-sm border border-slate-200 mb-8 grid md:grid-cols-4 gap-4">
  <input id="searchInput" type="text" placeholder="Sök bolag eller nyckelord…"
    class="md:col-span-2 w-full px-4 py-3 rounded-xl border border-slate-300 focus:ring-2 focus:ring-sky-500 outline-none">
  <select id="categoryFilter" class="w-full px-4 py-3 rounded-xl border border-slate-300 bg-white focus:ring-2 focus:ring-sky-500 outline-none">
    <option value="all">Alla kategorier</option>{category_options}
  </select>
  <select id="segmentFilter" class="w-full px-4 py-3 rounded-xl border border-slate-300 bg-white focus:ring-2 focus:ring-sky-500 outline-none">
    <option value="all">Alla målgrupper</option>{segment_options}
  </select>
</div>

<div class="flex flex-wrap items-center gap-3 mb-10">
  <span class="text-sm font-bold text-slate-500">Per kategori:</span>{category_links}
</div>

{featured}

<h2 class="text-2xl font-extrabold tracking-tight mb-4">Alla leverantörer</h2>
<p class="text-slate-500 text-sm mb-6" id="resultCount"></p>
<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6" id="directoryGrid">{cards}</div>
<p class="hidden text-center text-slate-500 py-12" id="noResults">Inga bolag matchar din filtrering.</p>
</main>

{cta_band("directory")}

<script>
(function () {{
  var search = document.getElementById('searchInput');
  var cat = document.getElementById('categoryFilter');
  var seg = document.getElementById('segmentFilter');
  var cards = document.querySelectorAll('#directoryGrid .company-card');
  var count = document.getElementById('resultCount');
  var empty = document.getElementById('noResults');

  function apply() {{
    var q = search.value.toLowerCase().trim();
    var c = cat.value, s = seg.value, shown = 0;
    cards.forEach(function (card) {{
      var okText = !q || card.textContent.toLowerCase().indexOf(q) !== -1;
      var okCat = c === 'all' || card.dataset.category === c;
      var okSeg = s === 'all' || card.dataset.segments.split(' ').indexOf(s) !== -1;
      var visible = okText && okCat && okSeg;
      card.classList.toggle('hidden', !visible);
      if (visible) shown++;
    }});
    count.textContent = 'Visar ' + shown + ' av {len(ordered)} bolag';
    empty.classList.toggle('hidden', shown > 0);
  }}

  [search, cat, seg].forEach(function (el) {{
    el.addEventListener('input', apply);
    el.addEventListener('change', apply);
  }});

  // Tillåt djuplänkning från segmentsidorna: /directory?segment=brf&kategori=energi
  var params = new URLSearchParams(location.search);
  if (params.get('segment')) seg.value = params.get('segment');
  if (params.get('kategori')) cat.value = params.get('kategori');
  apply();
}})();
</script>"""

    html = (T.head("Leverantörskatalog för proptech i Sverige | Proptechguiden",
                   f"Sök och filtrera bland {len(ordered)} svenska proptech-bolag. "
                   "Filtrera på kategori och målgrupp och hitta rätt leverantör.",
                   "/directory")
            + T.nav("directory") + body + T.footer())
    write(STATIC / "directory.html", html)


def build_company_pages(companies):
    """Profilsidor för betalande nivåer — en del av vad en partnerplats ger."""
    paid = [c for c in companies if c.get("tier") in ("partner", "verifierad")]

    # Sidor för bolag som inte längre har betald placering måste bort. Annars
    # ligger en gammal profil kvar och visar Partner-märkning i all evighet,
    # även efter att posten satts tillbaka till free.
    profile_dir = STATIC / "leverantor"
    if profile_dir.exists():
        current = {f"{c['slug']}.html" for c in paid}
        for stale in profile_dir.glob("*.html"):
            if stale.name not in current:
                stale.unlink()
                print(f"  tog bort {stale.relative_to(ROOT)} (inte längre betald placering)")

    built = 0
    for c in paid:
        usp = "".join(f'<li class="flex gap-3"><span class="text-emerald-600 font-bold">✓</span> {u}</li>'
                      for u in c.get("usp", []))
        usp_block = f'<ul class="space-y-3 text-slate-600 mb-8">{usp}</ul>' if usp else ""
        # Accepterar både {"title","text"} och {"name","url"} — annars renderas
        # rubriken "Kundcase" över tomma kort när nyckelnamnen inte matchar.
        case_html = []
        for case in c.get("cases", []):
            heading = case.get("title") or case.get("name") or ""
            text = case.get("text") or ""
            if not (heading or text):
                continue
            link = ""
            url = case.get("url", "")
            if url.startswith("http"):
                link = (f'<a href="{url}" target="_blank" rel="noopener noreferrer" '
                        f'class="text-sm font-bold text-sky-600 hover:underline">Läs caset →</a>')
            case_html.append(
                f'<div class="bg-white rounded-2xl border border-slate-200 p-6">'
                f'<h3 class="font-bold mb-2">{heading}</h3>'
                f'<p class="text-slate-600 text-sm mb-3">{text}</p>{link}</div>')
        cases = "".join(case_html)
        cases_block = (f'<section class="mt-12"><h2 class="text-2xl font-extrabold mb-4">Kundcase</h2>'
                       f'<div class="grid md:grid-cols-2 gap-6">{cases}</div></section>') if cases else ""

        body = f"""
<main class="max-w-4xl mx-auto px-6 py-12 flex-grow w-full">
{T.breadcrumbs([("Hem", "/"), ("Leverantörer", "/directory"), (c["name"], "")])}
<div class="flex items-start justify-between gap-4 mb-2">
  <h1 class="text-4xl font-extrabold tracking-tight">{c['name']}</h1>
  {tier_badge(c)}
</div>
<p class="text-sky-600 font-semibold mb-6">{T.CATEGORY_LABELS.get(c['category'], c['category'])}</p>
<p class="text-xl text-slate-600 mb-8">{c['description']}</p>
{usp_block}
<div class="flex flex-wrap gap-3 mb-4">{company_link(c)}</div>
<p class="text-sm text-slate-400">Målgrupper: {', '.join(T.SEGMENTS[s]['label'] for s in c.get('segments', []) if s in T.SEGMENTS)}</p>
{cases_block}
</main>

{partner_strip(companies, "Fler partners", exclude=c['slug'], limit=3, note=False)}

{cta_band('leverantor-' + c['slug'], need=c['category'],
          heading='Vill ni ha offert från ' + c['name'] + '?',
          text='Beskriv ert behov så förmedlar vi kontakten och tar samtidigt fram jämförbara alternativ.')}"""

        ld = json.dumps({"@context": "https://schema.org", "@graph": [
            {"@type": "Organization", "name": c["name"], "url": c["url"],
             "description": c["description"]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Hem", "item": T.BASE_URL + "/"},
                {"@type": "ListItem", "position": 2, "name": "Leverantörer",
                 "item": T.BASE_URL + "/directory"},
                {"@type": "ListItem", "position": 3, "name": c["name"],
                 "item": f"{T.BASE_URL}/leverantor/{c['slug']}"}]},
        ]}, ensure_ascii=False)
        html = (T.head(f"{c['name']} – proptech-leverantör | Proptechguiden",
                       c["description"][:155],
                       f"/leverantor/{c['slug']}",
                       extra_head=f'<script type="application/ld+json">{ld}</script>')
                + T.nav("directory") + body + T.footer())
        write(STATIC / "leverantor" / f"{c['slug']}.html", html)
        built += 1
    if built == 0:
        print("  (inga profilsidor — inga bolag har tier verifierad/partner ännu)")


# --------------------------------------------------------------------------
# Kategorisidor
# --------------------------------------------------------------------------

def category_pages(companies):
    """{kategori: sidinfo} för kategorier med tillräckligt många bolag."""
    return {cat: page for cat, page in T.CATEGORY_PAGES.items()
            if len([c for c in companies if c["category"] == cat]) >= T.CATEGORY_PAGE_MIN}


def build_category_pages(companies, guides):
    pages = category_pages(companies)

    # Samma städning som för profilsidorna: en kategori som faller under
    # minimigränsen eller byter slug ska inte lämna en gammal sida efter sig.
    cat_dir = STATIC / "kategori"
    if cat_dir.exists():
        current = {f"{p['slug']}.html" for p in pages.values()}
        for stale in cat_dir.glob("*.html"):
            if stale.name not in current:
                stale.unlink()
                print(f"  tog bort {stale.relative_to(ROOT)}")

    for cat, page in pages.items():
        label = T.CATEGORY_LABELS[cat]
        url = f"/kategori/{page['slug']}"
        members = sort_companies([c for c in companies if c["category"] == cat])

        segment_links = ""
        for seg_slug, seg in T.SEGMENTS.items():
            n = len([c for c in members if seg_slug in (c.get("segments") or [])])
            if n:
                segment_links += (
                    f'<a href="/directory?segment={seg_slug}&kategori={cat}" '
                    f'class="bg-white border border-slate-200 rounded-full px-4 py-2 text-sm '
                    f'font-semibold hover:border-sky-300 hover:text-sky-600 transition">'
                    f'{n} för {seg["label"].lower()}</a>')

        consider = "".join(
            f"""<div class="bg-white rounded-2xl border border-slate-200 p-6">
  <h3 class="font-bold text-lg mb-2">{title}</h3>
  <p class="text-slate-600">{text}</p>
</div>""" for title, text in page["consider"])

        cards = "".join(company_card(c) for c in members)

        extra_sections = "".join(
            f"""
<section class="max-w-4xl mx-auto px-6 py-8">
  <h2 class="text-3xl font-extrabold tracking-tight mb-4">{h2}</h2>
  <div class="space-y-4 text-slate-600">{"".join(p if p.startswith("<ul") else f"<p>{p}</p>" for p in paras)}</div>
</section>""" for h2, paras in page.get("sections", []))

        faq = "".join(
            f"""<details class="bg-white rounded-2xl border border-slate-200 p-6 group">
  <summary class="font-bold text-lg cursor-pointer list-none flex justify-between gap-4">{q}<span class="text-sky-600 group-open:rotate-45 transition-transform">+</span></summary>
  <p class="text-slate-600 mt-3">{a}</p>
</details>""" for q, a in page["faq"])

        related = [g for g in guides if g.get("need") == cat][:3]
        guide_block = ""
        if related:
            guide_cards = "".join(
                f"""<a href="/{g['slug']}" class="group bg-white rounded-2xl border border-slate-200 p-6 hover:border-sky-300 hover:shadow-md transition">
  <h3 class="font-bold text-lg mb-1 group-hover:text-sky-600">{g['title']}</h3>
  <p class="text-slate-500 text-sm">{g['summary']}</p>
</a>""" for g in related)
            guide_block = f"""
<section class="max-w-6xl mx-auto px-6 py-10">
  <h2 class="text-3xl font-extrabold tracking-tight mb-6">Läs mer</h2>
  <div class="grid md:grid-cols-3 gap-6">{guide_cards}</div>
</section>"""

        others = " · ".join(
            f'<a href="/kategori/{p["slug"]}" class="text-sky-600 font-semibold hover:underline">'
            f'{T.CATEGORY_LABELS[c]}</a>'
            for c, p in pages.items() if c != cat)

        body = f"""
<main class="flex-grow w-full">
<header class="max-w-6xl mx-auto px-6 pt-12 pb-4">
  {T.breadcrumbs([("Hem", "/"), ("Kategorier", "/kategorier"), (label, "")])}
  <p class="text-sky-600 font-bold uppercase tracking-wide text-sm mb-3">{label}</p>
  <h1 class="text-4xl md:text-5xl font-extrabold tracking-tight mb-5">{page['h1']}</h1>
  <p class="text-xl text-slate-600 max-w-3xl">{page['intro']}</p>
  <p class="text-slate-500 mt-6 mb-3">{len(members)} leverantörer i katalogen, varav</p>
  <div class="flex flex-wrap gap-3">{segment_links}</div>
</header>
{extra_sections}
<section class="max-w-6xl mx-auto px-6 py-10">
  <h2 class="text-3xl font-extrabold tracking-tight mb-6">Det här ska ni titta efter</h2>
  <div class="grid md:grid-cols-2 gap-6">{consider}</div>
</section>

<section id="leverantorer" class="max-w-6xl mx-auto px-6 py-10">
  <h2 class="text-3xl font-extrabold tracking-tight mb-2">Leverantörer inom {label.lower()}</h2>
  <p class="text-slate-500 mb-6">Betalda placeringar visas först och är märkta. Övriga i bokstavsordning.</p>
  <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">{cards}</div>
</section>

<section class="max-w-4xl mx-auto px-6 py-10">
  <h2 class="text-3xl font-extrabold tracking-tight mb-6">Vanliga frågor</h2>
  <div class="space-y-4">{faq}</div>
</section>
{guide_block}
<section class="max-w-6xl mx-auto px-6 py-6">
  <p class="text-slate-600"><span class="font-bold">Andra kategorier:</span> {others}</p>
</section>

{cta_band("kategori-" + page['slug'], need=cat,
          heading="Vill ni ha förslag inom " + label.lower() + "?",
          text="Beskriv er fastighet och vad ni vill lösa. Vi går igenom vilka leverantörer "
               "som passar er storlek och återkommer med förslag.")}
</main>"""

        collection = {"@type": "CollectionPage", "name": page["h1"], "url": T.BASE_URL + url,
                      "description": page["intro"], "inLanguage": "sv-SE"}
        if page.get("date_modified"):
            collection["dateModified"] = page["date_modified"]
        ld = json.dumps({"@context": "https://schema.org", "@graph": [
            {**collection,
             "mainEntity": {"@type": "ItemList", "numberOfItems": len(members),
                            "itemListElement": [
                                {"@type": "ListItem", "position": i + 1, "name": c["name"]}
                                for i, c in enumerate(members)]}},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in page["faq"]]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Hem", "item": T.BASE_URL + "/"},
                {"@type": "ListItem", "position": 2, "name": "Kategorier",
                 "item": T.BASE_URL + "/kategorier"},
                {"@type": "ListItem", "position": 3, "name": label, "item": T.BASE_URL + url}]},
        ]}, ensure_ascii=False)

        description = f"{page['intro'].split('. ')[0]}. {len(members)} leverantörer i Sverige."
        if page.get("description"):
            description = page["description"]
        elif len(description) > 160:
            description = f"{page['h1']}: {len(members)} leverantörer i Sverige, och vad ni ska titta efter innan ni väljer."
        html = (T.head(f"{page['title']} | Proptechguiden", _html.escape(description), url,
                       extra_head=f'<script type="application/ld+json">{ld}</script>')
                + T.nav("directory") + body + T.footer())
        write(cat_dir / f"{page['slug']}.html", html)


def category_href(companies, cat, fallback):
    """Länk till kategorisidan om den finns, annars till det filtrerade katalogläget."""
    page = category_pages(companies).get(cat)
    return f"/kategori/{page['slug']}" if page else fallback


# --------------------------------------------------------------------------
# Segmenthubbar
# --------------------------------------------------------------------------

def build_segment_pages(companies, guides):
    for slug, seg in T.SEGMENTS.items():
        pains = "".join(
            f"""<div class="bg-white rounded-2xl border border-slate-200 p-6">
  <h3 class="font-bold text-lg mb-2">{title}</h3>
  <p class="text-slate-600">{text}</p>
</div>""" for title, text in seg["pains"]
        )

        # Katalogingångar: en genväg per kategori som är relevant för målgruppen.
        cat_cards = ""
        for need in seg["needs"]:
            matching = [c for c in companies
                        if c["category"] == need and slug in c.get("segments", [])]
            href = category_href(companies, need, f"/directory?segment={slug}&kategori={need}")
            card_title = (T.CATEGORY_PAGES.get(need, {}).get("segment_titles", {}).get(slug)
                          or T.CATEGORY_LABELS[need])
            cat_cards += f"""
<a href="{href}" class="group bg-white rounded-2xl border border-slate-200 p-6 hover:border-sky-300 hover:shadow-md transition">
  <h3 class="font-bold text-lg mb-1 group-hover:text-sky-600">{card_title}</h3>
  <p class="text-slate-500 text-sm">{len(matching)} leverantörer för {seg['label'].lower()}</p>
</a>"""

        tool_cards = "".join(
            f"""<a href="/{t}" class="group bg-white rounded-2xl border border-slate-200 p-6 hover:border-sky-300 hover:shadow-md transition">
  <h3 class="font-bold text-lg mb-1 group-hover:text-sky-600">{T.TOOLS[t]['title']}</h3>
  <p class="text-slate-500 text-sm">{T.TOOLS[t]['desc']}</p>
</a>""" for t in seg["tools"] if t in T.TOOLS
        )

        seg_guides = [g for g in guides if slug in g.get("segments", [])][:6]
        guide_cards = "".join(
            f"""<a href="/{g['slug']}" class="group bg-white rounded-2xl border border-slate-200 p-6 hover:border-sky-300 hover:shadow-md transition">
  <h3 class="font-bold text-lg mb-1 group-hover:text-sky-600">{g['title']}</h3>
  <p class="text-slate-500 text-sm">{g['summary']}</p>
</a>""" for g in seg_guides
        )

        body = f"""
<main class="flex-grow w-full">
<header class="max-w-5xl mx-auto px-6 pt-12 pb-4">
  {T.breadcrumbs([("Hem", "/"), (seg["label"], "")])}
  <p class="text-sky-600 font-bold uppercase tracking-wide text-sm mb-3">För {seg['label'].lower()}</p>
  <h1 class="text-4xl md:text-6xl font-extrabold tracking-tight mb-5">{seg['title']}</h1>
  <p class="text-xl text-slate-600 max-w-2xl">{seg['tagline']} Vi kartlägger leverantörerna, räknar på affären och hjälper er hitta rätt leverantör.</p>
  <div class="flex flex-col sm:flex-row gap-4 mt-8">
    <a href="#offert" class="bg-sky-600 text-white px-8 py-4 rounded-xl font-bold hover:bg-sky-700 transition shadow-lg shadow-sky-600/25 text-center">Få förslag på leverantörer</a>
    <a href="/directory?segment={slug}" class="bg-white border border-slate-300 px-8 py-4 rounded-xl font-bold hover:border-slate-400 transition text-center">Se leverantörer</a>
  </div>
</header>

<section class="max-w-5xl mx-auto px-6 py-14">
  <h2 class="text-3xl font-extrabold tracking-tight mb-6">Utmaningarna vi hör oftast</h2>
  <div class="grid md:grid-cols-2 gap-6">{pains}</div>
</section>

<section class="max-w-5xl mx-auto px-6 py-8">
  <h2 class="text-3xl font-extrabold tracking-tight mb-6">Leverantörer per område</h2>
  <div class="grid md:grid-cols-2 gap-6">{cat_cards}</div>
</section>

{partner_strip(companies, "Utvalda partners för " + seg['label'].lower(), segment=slug, limit=6)}

<section class="max-w-5xl mx-auto px-6 py-8">
  <h2 class="text-3xl font-extrabold tracking-tight mb-6">Räkna på investeringen</h2>
  <div class="grid md:grid-cols-2 gap-6">{tool_cards}</div>
</section>

<section class="max-w-5xl mx-auto px-6 py-8">
  <h2 class="text-3xl font-extrabold tracking-tight mb-6">Guider för {seg['label'].lower()}</h2>
  <div class="grid md:grid-cols-2 gap-6">{guide_cards}</div>
</section>

<div id="offert">
{cta_band("segment-" + slug, segment=slug,
          heading="Beskriv ert behov",
          text="Ett formulär, tre minuter. Vi går igenom vilka leverantörer som kan passa er "
               "storlek och tidplan och återkommer med förslag.")}
</div>
</main>"""

        html = (T.head(f"{seg['title']} | Proptechguiden",
                       f"{seg['tagline']} Jämför leverantörer, räkna på ROI och hitta rätt "
                       f"leverantör för {seg['label'].lower()}.",
                       f"/{slug}")
                + T.nav(slug) + body + T.footer())
        write(STATIC / f"{slug}.html", html)


# --------------------------------------------------------------------------
# Verktyg och guider
# --------------------------------------------------------------------------

def build_tools_page():
    cards = "".join(
        f"""<a href="/{slug}" class="group bg-white rounded-2xl border border-slate-200 p-8 hover:border-sky-300 hover:shadow-md transition">
  <h2 class="text-2xl font-bold mb-2 group-hover:text-sky-600">{t['title']}</h2>
  <p class="text-slate-600">{t['desc']}</p>
  <span class="inline-block mt-4 font-bold text-sky-600">Öppna kalkylatorn →</span>
</a>""" for slug, t in T.TOOLS.items()
    )
    body = f"""
<main class="max-w-5xl mx-auto px-6 py-12 flex-grow w-full">
{T.breadcrumbs([("Hem", "/"), ("Verktyg", "/verktyg")])}
<h1 class="text-4xl md:text-5xl font-extrabold tracking-tight mb-4">Kalkylatorer för fastighetsteknik</h1>
<p class="text-xl text-slate-600 mb-10 max-w-2xl">Räkna på investeringen innan ni går ut med förfrågan. Alla kalkylatorer bygger på era egna siffror.</p>
<div class="grid md:grid-cols-2 gap-6">{cards}</div>
</main>
{cta_band("verktyg")}"""
    html = (T.head("Kalkylatorer för proptech och fastighetsdrift | Proptechguiden",
                   "Räkna på ROI, återbetalningstid och besparing för proptech-investeringar "
                   "med våra kostnadsfria kalkylatorer.",
                   "/verktyg")
            + T.nav("verktyg") + body + T.footer())
    write(STATIC / "verktyg.html", html)


def build_guides_page(guides):
    def card(g):
        sponsor = ""
        if g.get("sponsor"):
            s = g["sponsor"]
            sponsor = (f'<p class="text-xs text-slate-400 mt-3">I samarbete med '
                       f'<span class="font-bold text-slate-600">{s}</span></p>')
        badge = ('<span class="text-xs font-bold px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800">PDF</span>'
                 if g.get("gated") else "")
        return f"""<a href="/{g['slug']}" class="group bg-white rounded-2xl border border-slate-200 p-6 hover:border-sky-300 hover:shadow-md transition flex flex-col">
  <div class="flex items-start justify-between gap-2 mb-2">
    <h3 class="text-lg font-bold group-hover:text-sky-600">{g['title']}</h3>{badge}
  </div>
  <p class="text-slate-600 text-sm flex-grow">{g['summary']}</p>{sponsor}
</a>"""

    sections = ""
    for slug, seg in T.SEGMENTS.items():
        matching = [g for g in guides if slug in g.get("segments", [])]
        if not matching:
            continue
        sections += f"""
<section class="mb-14">
  <h2 class="text-2xl font-extrabold tracking-tight mb-1">För {seg['label'].lower()}</h2>
  <p class="text-slate-500 mb-6">{seg['tagline']}</p>
  <div class="grid md:grid-cols-3 gap-6">{''.join(card(g) for g in matching)}</div>
</section>"""

    open_slots = [g for g in guides if g.get("sponsor_slot_open") and not g.get("sponsor")]
    sponsor_pitch = f"""
<section class="max-w-5xl mx-auto px-6 pb-16">
  <div class="bg-slate-900 text-white rounded-2xl p-8 md:p-10">
    <h2 class="text-2xl font-extrabold tracking-tight mb-3">Sponsra en guide</h2>
    <p class="text-slate-300 mb-6 max-w-2xl">Våra guider laddas ner av fastighetsägare, förvaltare
    och BRF-styrelser som står inför ett konkret beslut. Som exklusiv sponsor står ert namn på guiden,
    ni får er logotyp i PDF:en och samtliga nedladdningsleads som samtyckt till kontakt.
    Just nu finns {len(open_slots)} lediga sponsorplatser.</p>
    <a href="/for-leverantorer#sponsring" class="inline-block bg-white text-slate-900 px-6 py-3 rounded-xl font-bold hover:bg-slate-100 transition">Se upplägg och priser</a>
  </div>
</section>"""

    body = f"""
<main class="max-w-5xl mx-auto px-6 py-12 flex-grow w-full">
{T.breadcrumbs([("Hem", "/"), ("Guider", "/guider")])}
<h1 class="text-4xl md:text-5xl font-extrabold tracking-tight mb-4">Guider för fastighetsbranschen</h1>
<p class="text-xl text-slate-600 mb-12 max-w-2xl">Oberoende genomgångar av regelverk, teknik och affärsvärde – sorterade efter vem du är.</p>
{sections}
</main>
{sponsor_pitch}"""
    html = (T.head("Guider om proptech, ESG och fastighetsteknik | Proptechguiden",
                   "Oberoende guider om ESG-rapportering, smarta byggnader, cybersäkerhet och ROI "
                   "för fastighetsägare, förvaltare och BRF:er.",
                   "/guider")
            + T.nav("guider") + body + T.footer())
    write(STATIC / "guider.html", html)


# --------------------------------------------------------------------------
# Säljsidan
# --------------------------------------------------------------------------

def build_partner_page(companies, guides):
    total = len(companies)
    open_slots = len([g for g in guides if g.get("sponsor_slot_open") and not g.get("sponsor")])

    def tier_card(name, price, note, features, highlight=False):
        items = "".join(
            f'<li class="flex gap-3"><span class="text-emerald-600 font-bold">✓</span><span>{f}</span></li>'
            for f in features)
        border = "border-sky-500 ring-2 ring-sky-100" if highlight else "border-slate-200"
        tag = ('<span class="absolute -top-3 left-6 bg-sky-600 text-white text-xs font-bold px-3 py-1 rounded-full">Vanligast</span>'
               if highlight else "")
        return f"""<div class="relative bg-white rounded-2xl border {border} p-8 flex flex-col">
  {tag}
  <h3 class="text-xl font-extrabold mb-1">{name}</h3>
  <p class="text-3xl font-extrabold tracking-tight mb-1">{price}</p>
  <p class="text-sm text-slate-500 mb-6">{note}</p>
  <ul class="space-y-3 text-slate-600 text-sm flex-grow">{items}</ul>
  <a href="#ansok" class="mt-8 text-center bg-slate-900 text-white px-6 py-3 rounded-xl font-bold hover:bg-slate-800 transition">Ansök</a>
</div>"""

    categories = "".join(f'<option value="{k}">{v}</option>' for k, v in T.CATEGORY_LABELS.items())
    segment_checks = "".join(
        f"""<label class="flex items-center gap-2 text-sm"><input type="checkbox" name="segments" value="{k}"
        class="h-4 w-4 rounded border-slate-300"> {v['label']}</label>"""
        for k, v in T.SEGMENTS.items())
    product_checks = "".join(
        f"""<label class="flex items-center gap-2 text-sm"><input type="checkbox" name="products" value="{k}"
        class="h-4 w-4 rounded border-slate-300"> {v}</label>"""
        for k, v in {"partner_990": "Partnerplats 990 kr/mån", "verifierad": "Verifierad profil",
                     "leads": "Kvalificerade leads", "guide_sponsor": "Guide-sponsring"}.items())

    inp = ("w-full px-4 py-3 rounded-xl border border-slate-300 focus:ring-2 "
           "focus:ring-sky-500 focus:border-transparent outline-none transition")

    body = f"""
<main class="flex-grow w-full">
<header class="max-w-5xl mx-auto px-6 pt-12 pb-6">
  {T.breadcrumbs([("Hem", "/"), ("För leverantörer", "/for-leverantorer")])}
  <h1 class="text-4xl md:text-6xl font-extrabold tracking-tight mb-5">Nå fastighetsägare som <span class="gradient-text">redan räknar på affären</span></h1>
  <p class="text-xl text-slate-600 max-w-2xl">Proptechguiden ägs och drivs av <strong>Adviseo</strong> och byggs upp som en oberoende ingång när svenska fastighetsägare,
  förvaltare och BRF:er ska välja teknikleverantör. {total} bolag finns i katalogen. Betalda placeringar märks alltid som betald placering.</p>
  <p class="mt-4 max-w-2xl text-sm text-slate-500 border-l-4 border-sky-200 pl-4">Sajten är i ett tidigt skede och trafiken är
  fortfarande liten. Vi lovar därför ingen volym av besökare eller leads, utan en tydlig placering och en rapport
  över vad den faktiskt ger.</p>
</header>

<section class="max-w-5xl mx-auto px-6 py-10">
  <div class="bg-amber-50 border-2 border-amber-300 rounded-2xl p-8 relative">
    <span class="absolute -top-4 left-8 bg-amber-500 text-white text-sm font-bold px-4 py-1 rounded-full">Introduktionspris – 10 platser kvar</span>
    <div class="flex flex-col md:flex-row md:items-center gap-6">
      <div class="flex-grow">
        <h2 class="text-2xl font-extrabold mb-1">Partnerplats – 990 kr/mån <span class="text-sm font-normal text-slate-500">exkl. moms</span></h2>
        <p class="text-slate-600 mb-3">6 månaders bindning. Sorteras överst i din kategori, märkt "Partner (betald placering)", utökad profil med logotyp, USP:ar, kundcase och följbar länk. Matchade BRF-leads och kvartalsrapport.</p>
        <ul class="flex flex-wrap gap-x-6 gap-y-1 text-sm text-slate-700">
          <li class="flex gap-2"><span class="text-emerald-600 font-bold">✓</span> Överst i kategorin</li>
          <li class="flex gap-2"><span class="text-emerald-600 font-bold">✓</span> Logotyp &amp; profil</li>
          <li class="flex gap-2"><span class="text-emerald-600 font-bold">✓</span> Matchade leads</li>
          <li class="flex gap-2"><span class="text-emerald-600 font-bold">✓</span> Kvartalsrapport</li>
        </ul>
      </div>
      <div class="flex flex-col gap-3 shrink-0">
        <a href="#ansok" class="text-center bg-amber-600 text-white px-8 py-3 rounded-xl font-bold hover:bg-amber-700 transition shadow">Ansök nu</a>
        <p class="text-xs text-center text-slate-500">Eller mejla <a href="mailto:sales@adviseo.se" class="text-sky-600 hover:underline">sales@adviseo.se</a></p>
      </div>
    </div>
  </div>
</section>

<section class="max-w-5xl mx-auto px-6 py-10 grid md:grid-cols-3 gap-6">
  <div class="bg-white rounded-2xl border border-slate-200 p-6">
    <p class="text-3xl font-extrabold gradient-text mb-1">01</p>
    <h2 class="font-bold text-lg mb-2">Synlighet i katalogen</h2>
    <p class="text-slate-600 text-sm">Fast månadskostnad för topplacering, logotyp, följbar länk och utökad profilsida.</p>
  </div>
  <div class="bg-white rounded-2xl border border-slate-200 p-6">
    <p class="text-3xl font-extrabold gradient-text mb-1">02</p>
    <h2 class="font-bold text-lg mb-2">Kvalificerade leads</h2>
    <p class="text-slate-600 text-sm">Betala per lead där yta, tidsram, budgetläge och beslutsroll redan är kartlagt.</p>
  </div>
  <div class="bg-white rounded-2xl border border-slate-200 p-6">
    <p class="text-3xl font-extrabold gradient-text mb-1">03</p>
    <h2 class="font-bold text-lg mb-2">Sponsrade guider</h2>
    <p class="text-slate-600 text-sm">Exklusivt avsändarskap på våra nedladdningsbara guider. {open_slots} platser lediga.</p>
  </div>
</section>

<section class="max-w-6xl mx-auto px-6 py-12">
  <h2 class="text-3xl font-extrabold tracking-tight mb-2">01. Placering i katalogen</h2>
  <p class="text-slate-600 mb-8 max-w-2xl">Alla bolag finns med gratis. Betalande nivåer sorteras överst,
  får följbar länk och en egen profilsida.</p>
  <div class="grid md:grid-cols-3 gap-6">
    {tier_card("Grundpost", "0 kr", "Alltid gratis", [
        "Namn, kategori och beskrivning",
        "Länk till er webbplats (nofollow)",
        "Sorteras i bokstavsordning",
        "Vi lägger in er utan att ni ansöker",
    ])}
    {tier_card("Verifierad profil", "Från 1 900 kr/mån", "Bindningstid 6 mån", [
        "Verifierad-märkning i katalogen",
        "Sorteras före gratisposter",
        "Egen profilsida med USP:ar och kundcase",
        "Följbar (dofollow) länk",
        "Ni äger och uppdaterar er egen text",
    ], highlight=True)}
    {tier_card("Partnerplats", "990 kr/mån", "Exkl. moms · Bindningstid 6 mån", [
        "Sorteras överst i er kategori",
        "Märkt &quot;Partner (betald placering)&quot;",
        "Utökad profil: logotyp, USP:ar, kundcase",
        "Följbar länk från katalog och profilsida",
        "Matchade BRF-leads (receives_leads)",
        "Kvartalsrapport med trafik och leads",
    ])}
  </div>
</section>

<section class="max-w-6xl mx-auto px-6 py-12">
  <h2 class="text-3xl font-extrabold tracking-tight mb-2">02. Kvalificerade leads</h2>
  <p class="text-slate-600 mb-8 max-w-2xl">Varje förfrågan på sajten går genom samma kvalificering.
  Vi poängsätter leadet innan det skickas vidare, så ni betalar efter hur nära ett avslut det faktiskt är.</p>
  <div class="bg-white rounded-2xl border border-slate-200 overflow-x-auto">
    <table class="w-full text-sm min-w-[640px]">
      <thead class="bg-slate-50 text-left">
        <tr>
          <th class="px-6 py-4 font-bold">Betyg</th>
          <th class="px-6 py-4 font-bold">Vad det betyder</th>
          <th class="px-6 py-4 font-bold">Riktpris</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-slate-100">
        <tr>
          <td class="px-6 py-4"><span class="font-bold text-emerald-600">A</span></td>
          <td class="px-6 py-4 text-slate-600">Beslutsfattare, beslutad budget, igång inom 3 månader, portfölj över 10 000 kvm</td>
          <td class="px-6 py-4 font-semibold">2 500–4 000 kr</td>
        </tr>
        <tr>
          <td class="px-6 py-4"><span class="font-bold text-amber-600">B</span></td>
          <td class="px-6 py-4 text-slate-600">Tydligt behov och tidplan, budget under beredning</td>
          <td class="px-6 py-4 font-semibold">900–1 500 kr</td>
        </tr>
        <tr>
          <td class="px-6 py-4"><span class="font-bold text-slate-500">C</span></td>
          <td class="px-6 py-4 text-slate-600">Orienterande intresse, ingen tidplan eller budget</td>
          <td class="px-6 py-4 font-semibold">Ingår i partnerplacering</td>
        </tr>
      </tbody>
    </table>
  </div>
  <p class="text-sm text-slate-500 mt-4">Leads delas bara vidare när användaren aktivt samtyckt till att bli kontaktad.
  Vi säljer aldrig samma lead till fler än tre leverantörer.</p>
</section>

<section id="sponsring" class="max-w-6xl mx-auto px-6 py-12">
  <h2 class="text-3xl font-extrabold tracking-tight mb-2">03. Sponsra en guide</h2>
  <p class="text-slate-600 mb-8 max-w-2xl">Våra nedladdningsbara guider laddas ner av personer som står inför
  ett konkret beslut. Som exklusiv sponsor står ni som avsändare tillsammans med oss.</p>
  <div class="grid md:grid-cols-2 gap-6">
    <div class="bg-white rounded-2xl border border-slate-200 p-8">
      <h3 class="font-bold text-lg mb-4">Vad ingår</h3>
      <ul class="space-y-3 text-slate-600 text-sm">
        <li class="flex gap-3"><span class="text-emerald-600 font-bold">✓</span> &quot;I samarbete med [ert bolag]&quot; på guidesida och i PDF</li>
        <li class="flex gap-3"><span class="text-emerald-600 font-bold">✓</span> Er logotyp på omslag och i sidfot</li>
        <li class="flex gap-3"><span class="text-emerald-600 font-bold">✓</span> Ett uppslag där ni får presentera er lösning</li>
        <li class="flex gap-3"><span class="text-emerald-600 font-bold">✓</span> Samtliga nedladdningsleads som samtyckt till kontakt</li>
        <li class="flex gap-3"><span class="text-emerald-600 font-bold">✓</span> Exklusivitet i kategorin under avtalstiden</li>
      </ul>
    </div>
    <div class="bg-white rounded-2xl border border-slate-200 p-8">
      <h3 class="font-bold text-lg mb-4">Upplägg</h3>
      <p class="text-3xl font-extrabold tracking-tight mb-1">Från 19 000 kr</p>
      <p class="text-sm text-slate-500 mb-6">Per guide och 6-månadersperiod</p>
      <p class="text-slate-600 text-sm mb-4">Redaktionellt innehåll skrivs alltid av oss. Sponsorn påverkar
      inte rekommendationerna i guiden — det är förutsättningen för att den ska vara värd att ladda ner.</p>
      <p class="text-slate-600 text-sm">Just nu <b>{open_slots} lediga platser</b>. <a href="/guider" class="text-sky-600 font-bold hover:underline">Se guiderna</a></p>
    </div>
  </div>
</section>

<section id="ansok" class="max-w-3xl mx-auto px-6 py-16">
  <h2 class="text-3xl font-extrabold tracking-tight mb-3">Intresseanmälan</h2>
  <p class="text-slate-600 mb-8">Berätta vad ni är intresserade av så återkommer vi inom två arbetsdagar
  med upplägg, priser och lediga placeringar.</p>
  <div class="bg-white rounded-2xl border border-slate-200 shadow-sm p-8">
    <form id="partner-form" class="space-y-5" novalidate>
      <div class="grid md:grid-cols-2 gap-5">
        <div><label class="block text-sm font-semibold text-slate-700 mb-1.5" for="p-company">Bolag *</label>
          <input id="p-company" name="company" class="{inp}" required></div>
        <div><label class="block text-sm font-semibold text-slate-700 mb-1.5" for="p-website">Webbplats</label>
          <input id="p-website" name="website" class="{inp}" placeholder="https://"></div>
        <div><label class="block text-sm font-semibold text-slate-700 mb-1.5" for="p-name">Kontaktperson</label>
          <input id="p-name" name="name" class="{inp}"></div>
        <div><label class="block text-sm font-semibold text-slate-700 mb-1.5" for="p-email">E-post *</label>
          <input id="p-email" name="email" type="email" class="{inp}" required></div>
        <div><label class="block text-sm font-semibold text-slate-700 mb-1.5" for="p-phone">Telefon</label>
          <input id="p-phone" name="phone" type="tel" class="{inp}"></div>
        <div><label class="block text-sm font-semibold text-slate-700 mb-1.5" for="p-category">Kategori</label>
          <select id="p-category" name="category" class="{inp}"><option value="">Välj kategori</option>{categories}</select></div>
      </div>
      <fieldset>
        <legend class="block text-sm font-semibold text-slate-700 mb-2">Vilka målgrupper säljer ni till?</legend>
        <div class="flex flex-wrap gap-4">{segment_checks}</div>
      </fieldset>
      <fieldset>
        <legend class="block text-sm font-semibold text-slate-700 mb-2">Vad är ni intresserade av?</legend>
        <div class="flex flex-wrap gap-4">{product_checks}</div>
      </fieldset>
      <div><label class="block text-sm font-semibold text-slate-700 mb-1.5" for="p-message">Meddelande</label>
        <textarea id="p-message" name="message" rows="3" class="{inp}"></textarea></div>
      <p class="text-sm text-red-600 hidden" id="p-error"></p>
      <button type="submit" class="w-full bg-sky-600 text-white px-6 py-3.5 rounded-xl font-bold hover:bg-sky-700 transition shadow-lg shadow-sky-600/25">Skicka intresseanmälan</button>
    </form>
  </div>
</section>
</main>

<script>
(function () {{
  var form = document.getElementById('partner-form');
  var err = document.getElementById('p-error');
  var btn = form.querySelector('button[type=submit]');

  form.addEventListener('submit', function (e) {{
    e.preventDefault();
    var d = new FormData(form);
    if (!d.get('company') || !d.get('email')) {{
      err.textContent = 'Fyll i bolag och e-post.';
      err.classList.remove('hidden');
      return;
    }}
    err.classList.add('hidden');
    btn.disabled = true;
    btn.textContent = 'Skickar…';

    fetch('/api/partner-ansokan', {{
      method: 'POST',
      headers: {{ 'Content-Type': 'application/json' }},
      body: JSON.stringify({{
        company: d.get('company'),
        email: d.get('email'),
        name: d.get('name') || null,
        phone: d.get('phone') || null,
        website: d.get('website') || null,
        category: d.get('category') || null,
        segments: d.getAll('segments'),
        products: d.getAll('products'),
        message: d.get('message') || null,
        source: 'for-leverantorer'
      }})
    }}).then(function (r) {{
      if (!r.ok) throw new Error('http ' + r.status);
      if (typeof gtag === 'function') gtag('event', 'partner_application', {{ products: d.getAll('products').join(',') }});
      form.parentNode.innerHTML =
        '<div class="text-center py-8">' +
        '<h3 class="text-2xl font-extrabold mb-2">Tack! Vi hör av oss.</h3>' +
        '<p class="text-slate-600">Ni får en bekräftelse på mejlen och besked inom två arbetsdagar.</p></div>';
    }}).catch(function () {{
      btn.disabled = false;
      btn.textContent = 'Skicka intresseanmälan';
      err.textContent = 'Något gick fel. Mejla oss på info@proptechguiden.se så löser vi det.';
      err.classList.remove('hidden');
    }});
  }});
}})();
</script>"""

    html = (T.head("Bli partner – synlighet och leads | Proptechguiden",
                   "Nå svenska fastighetsägare, förvaltare och BRF:er. Katalogplacering, "
                   "kvalificerade leads och sponsrade guider på Proptechguiden.",
                   "/for-leverantorer")
            + T.nav("for-leverantorer") + body + T.footer())
    write(STATIC / "for-leverantorer.html", html)


# --------------------------------------------------------------------------
# Sitemap
# --------------------------------------------------------------------------

def _lastmod(url):
    """Datum då sidan senast ändrades: senaste commit, eller idag om filen är
    ändrad men inte committad. Att stämpla alla sidor med dagens datum vid varje
    bygge lär Google att ignorera lastmod helt."""
    today = date.today().isoformat()
    rel = "static/index.html" if url == "/" else f"static{url}.html"
    try:
        dirty = subprocess.run(["git", "status", "--porcelain", "--", rel],
                               cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        if dirty:
            return today
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", rel],
                             cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        return out or today
    except (OSError, subprocess.CalledProcessError):
        return today


def build_sitemap(companies, guides):
    urls = ["/", "/directory", "/verktyg", "/guider", "/for-leverantorer",
            "/kategorier", "/om-sajten", "/privacy-policy"]
    urls += [f"/{s}" for s in T.SEGMENTS]
    urls += [f"/{t}" for t in T.TOOLS]
    urls += [f"/{g['slug']}" for g in guides]
    urls += [f"/kategori/{p['slug']}" for p in category_pages(companies).values()]
    urls += [f"/leverantor/{c['slug']}" for c in companies
             if c.get("tier") in ("partner", "verifierad")]

    seen, ordered = set(), []
    for u in urls:
        if u not in seen:
            seen.add(u)
            ordered.append(u)

    # Varje URL i sitemap måste ha en sida bakom sig, annars ger Google 404.
    missing = [u for u in ordered
               if not (STATIC / ("index.html" if u == "/" else f"{u.lstrip('/')}.html")).exists()]
    if missing:
        print(f"Bygget stoppat — sitemap pekar på sidor som saknas: {missing}", file=sys.stderr)
        raise SystemExit(1)

    entries = "".join(
        f"  <url>\n    <loc>{T.BASE_URL}{u}</loc>\n    <lastmod>{_lastmod(u)}</lastmod>\n  </url>\n"
        for u in ordered)
    write(STATIC / "sitemap.xml",
          '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          f"{entries}</urlset>\n")


def build_index(companies, guides):
    """Startsidan har ett jobb: sortera besökaren på målgrupp inom en skärmhöjd."""
    seg_cards = ""
    for slug, seg in T.SEGMENTS.items():
        count = len([c for c in companies if slug in c.get("segments", [])])
        seg_cards += f"""
<a href="/{slug}" class="group bg-white rounded-2xl border border-slate-200 p-8 hover:border-sky-300 hover:shadow-lg transition flex flex-col">
  <h3 class="text-2xl font-extrabold tracking-tight mb-2 group-hover:text-sky-600">{seg['label']}</h3>
  <p class="text-slate-600 flex-grow">{seg['tagline']}</p>
  <p class="text-sm text-slate-400 mt-4">{count} leverantörer · {len([g for g in guides if slug in g.get('segments', [])])} guider</p>
  <span class="mt-4 font-bold text-sky-600">Till er ingång →</span>
</a>"""

    tool_cards = "".join(
        f"""<a href="/{slug}" class="group bg-white rounded-2xl border border-slate-200 p-6 hover:border-sky-300 hover:shadow-md transition">
  <h3 class="font-bold text-lg mb-1 group-hover:text-sky-600">{t['title']}</h3>
  <p class="text-slate-500 text-sm">{t['desc']}</p>
</a>""" for slug, t in T.TOOLS.items())

    guide_cards = "".join(
        f"""<a href="/{g['slug']}" class="group bg-white rounded-2xl border border-slate-200 p-6 hover:border-sky-300 hover:shadow-md transition">
  <h3 class="font-bold text-lg mb-1 group-hover:text-sky-600">{g['title']}</h3>
  <p class="text-slate-500 text-sm">{g['summary']}</p>
</a>""" for g in guides[:6])

    body = f"""
<main class="flex-grow w-full">
<header class="max-w-5xl mx-auto px-6 pt-16 pb-8 text-center">
  <h1 class="text-5xl md:text-7xl font-extrabold tracking-tight mb-6">Digitaliseringen av <span class="gradient-text">svenska fastigheter.</span></h1>
  <p class="text-xl text-slate-600 max-w-2xl mx-auto">Oberoende guide till fastighetsteknik. Vi kartlägger {len(companies)} leverantörer,
  räknar på affären och hjälper er hitta rätt leverantör.</p>
</header>

<section class="max-w-6xl mx-auto px-6 py-10">
  <h2 class="text-center text-sm font-bold uppercase tracking-wide text-slate-400 mb-8">Välj din ingång</h2>
  <div class="grid md:grid-cols-3 gap-6">{seg_cards}</div>
</section>

<section class="max-w-6xl mx-auto px-6 py-10">
  <div class="bg-slate-900 text-white rounded-2xl p-8 md:p-12 grid md:grid-cols-3 gap-8 items-center">
    <div class="md:col-span-2">
      <h2 class="text-3xl font-extrabold tracking-tight mb-3">{len(companies)} leverantörer i katalogen</h2>
      <p class="text-slate-300">Filtrera på kategori och målgrupp, jämför lösningar och gå vidare till de bolag som passar er.</p>
    </div>
    <a href="/directory" class="bg-white text-slate-900 px-6 py-4 rounded-xl font-bold hover:bg-slate-100 transition text-center">Öppna katalogen</a>
  </div>
</section>

<section class="max-w-6xl mx-auto px-6 py-10">
  <h2 class="text-3xl font-extrabold tracking-tight mb-6">Räkna på investeringen</h2>
  <div class="grid md:grid-cols-2 gap-6">{tool_cards}</div>
</section>

{partner_strip(companies, "Utvalda partners")}

<section class="max-w-6xl mx-auto px-6 py-10">
  <div class="flex items-end justify-between mb-6 gap-4">
    <h2 class="text-3xl font-extrabold tracking-tight">Guider</h2>
    <a href="/guider" class="font-bold text-sky-600 hover:underline whitespace-nowrap">Alla guider →</a>
  </div>
  <div class="grid md:grid-cols-3 gap-6">{guide_cards}</div>
</section>

{cta_band("startsida")}
</main>"""

    html = (T.head("Proptechguiden | Fastighetsteknik för ägare, förvaltare och BRF:er",
                   f"Oberoende guide till proptech i Sverige. Jämför {len(companies)} leverantörer, "
                   "räkna på ROI och hitta rätt leverantör för er fastighet.",
                   "/")
            + T.nav() + body + T.footer())
    write(STATIC / "index.html", html)


def main():
    companies = load("companies.json")
    guides = load("guides.json")
    validate_companies(companies)
    print(f"Bygger sajten från {len(companies)} bolag och {len(guides)} guider:")
    build_index(companies, guides)
    build_directory(companies)
    build_company_pages(companies)
    build_category_pages(companies, guides)
    build_segment_pages(companies, guides)
    build_tools_page()
    build_guides_page(guides)
    build_partner_page(companies, guides)
    build_sitemap(companies, guides)
    print("Klart.")


if __name__ == "__main__":
    main()
