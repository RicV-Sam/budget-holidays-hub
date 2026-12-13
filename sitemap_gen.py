import os
import datetime
import json
import re

base_url = "https://budgetholidayshub.com"


def article_date_modified(path):
    """Return an Article's declared dateModified when the page provides one."""
    page_path = os.path.join(path, "index.html") if path else "index.html"
    if not os.path.isfile(page_path):
        return None

    with open(page_path, encoding="utf-8", errors="ignore") as page_file:
        html = page_file.read()

    json_ld_blocks = re.findall(
        r'<script\b[^>]*\btype=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )

    def find_article_date(value):
        if isinstance(value, dict):
            page_type = value.get("@type")
            if page_type == "Article" or (
                isinstance(page_type, list) and "Article" in page_type
            ):
                return value.get("dateModified")
            for child in value.values():
                result = find_article_date(child)
                if result:
                    return result
        elif isinstance(value, list):
            for child in value:
                result = find_article_date(child)
                if result:
                    return result
        return None

    for raw_json in json_ld_blocks:
        try:
            date_modified = find_article_date(json.loads(raw_json))
        except json.JSONDecodeError:
            continue
        if not date_modified:
            continue
        try:
            datetime.date.fromisoformat(date_modified)
        except (TypeError, ValueError):
            continue
        return date_modified

    return None


def resolved_lastmod(path, fallback):
    """Prefer a page's verifiable Article date over rollout-date fallbacks."""
    if path in {"", "visit-uk/", "guides/", "planner/", "calculator/"}:
        # New directory, planning tools and home feature, not a sitewide
        # timestamp bump for the shared typographic and navigation changes.
        fallback = "2026-12-13"
    return article_date_modified(path) or fallback


substantive_2026_10_17_lastmod_paths = {"guides/", "calculator/", "planner/", "contact/"}
substantive_2026_09_08_lastmod_paths = {"guides/", "guides/cheap-holidays-spain-from-uk/"}
substantive_2026_09_05_lastmod_paths = {"", "about/", "visit-uk/"}

focus_pages = [
    "guides/cheap-holidays-spain-from-uk/",
    "guides/best-travel-booking-websites-uk/",
    "guides/greece-vs-turkey-all-inclusive/",
    "guides/cheap-holidays-turkey-all-inclusive-from-uk/",
    "guides/cheap-holidays-mauritius-from-uk/"
]

current_sprint_lastmod_paths = {
    "",
    "about/",
    "affiliate-disclosure/",
    "contact/",
    "editorial-standards/",
    "guides/",
    "guides/best-travel-booking-websites-uk/",
    "guides/cheap-family-holidays-spain/",
    "guides/cheap-holidays-antalya-from-uk/",
    "guides/cheap-holidays-greece-from-uk/",
    "guides/cheap-holidays-lanzarote-from-uk/",
    "guides/cheap-holidays-mauritius-from-uk/",
    "guides/cheap-holidays-spain-from-uk/",
    "guides/cheap-holidays-turkey-all-inclusive-from-uk/",
    "guides/cheap-holidays-zante-from-uk/",
    "guides/cheapest-holidays-under-500-uk/",
    "guides/greece-vs-turkey-all-inclusive/",
    "guides/prague-vs-budapest/",
    "guides/spain-vs-greece-holidays/",
    "guides/spain-vs-portugal-holidays/",
    "guides/turkey-vs-spain-all-inclusive/",
    "guides/tenerife-vs-antalya-winter-sun/",
    "how-we-research/",
    "planner/",
    "privacy/",
    "terms/",
    "visit-uk/",
    "visit-uk/avoid-motorway-fuel-prices/",
    "visit-uk/gatwick-airport-to-london/",
    "visit-uk/london-on-a-budget/",
    "visit-uk/supermarkets-for-tourists/",
}

substantive_2026_08_28_lastmod_paths = {
    "visit-uk/",
    "visit-uk/supermarkets-for-tourists/",
}

substantive_2026_08_25_lastmod_paths = {
    "guides/",
    "guides/greece-vs-turkey-all-inclusive/",
}

substantive_2026_08_24_lastmod_paths = {
    "visit-uk/",
    "visit-uk/lands-end-cornwall-on-a-budget/",
}

substantive_2026_08_18_lastmod_paths = {
    "guides/",
    "guides/cheap-holidays-mauritius-from-uk/",
}

substantive_2026_08_04_lastmod_paths = {
    "guides/",
    "guides/greece-vs-turkey-all-inclusive/",
}

substantive_2026_08_11_lastmod_paths = {
    "guides/",
    "guides/best-travel-booking-websites-uk/",
    "guides/free-audiobook-trial-uk/",
    "visit-uk/",
    "visit-uk/avoid-motorway-fuel-prices/",
}

substantive_2026_08_12_lastmod_paths = {
    "affiliate-disclosure/",
    "guides/",
    "guides/travel-essentials-amazon-uk/",
}

# Only use this date for pages whose visible main content received a
# substantive review. Site-shell navigation updates alone do not qualify.
substantive_2026_07_28_lastmod_paths = {
    "",
    "about/",
    "editorial-standards/",
    "guides/",
    "guides/greece-vs-turkey-all-inclusive/",
    "how-we-research/",
    "visit-uk/",
    "visit-uk/gatwick-airport-to-london/",
    "visit-uk/london-on-a-budget/",
}

pages = [
    ("", "daily", "1.0"),
    ("visit-uk/", "weekly", "1.0"),
    ("visit-uk/uk-trip-cost-7-days/", "weekly", "0.9"),
    ("visit-uk/best-uk-airport-for-your-itinerary/", "weekly", "0.9"),
    ("visit-uk/car-hire-and-driving-in-the-uk/", "weekly", "0.9"),
    ("visit-uk/first-24-hours-in-the-uk/", "weekly", "0.9"),
    ("visit-uk/choosing-uk-accommodation/", "weekly", "0.9"),
    ("visit-uk/family-and-accessible-airport-transfers/", "weekly", "0.9"),
    ("visit-uk/heathrow-airport-to-london/", "weekly", "0.9"),
    ("visit-uk/uk-itinerary-7-days-without-car/", "weekly", "0.9"),
    ("visit-uk/uk-eta-or-visitor-visa/", "weekly", "0.9"),
    ("visit-uk/contactless-or-oyster-for-visitors/", "weekly", "0.9"),

    ("visit-uk/lands-end-cornwall-on-a-budget/", "weekly", "0.9"),
    ("visit-uk/avoid-motorway-fuel-prices/", "weekly", "0.9"),
    ("visit-uk/gatwick-airport-to-london/", "weekly", "0.9"),
    ("visit-uk/london-on-a-budget/", "weekly", "0.9"),
    ("visit-uk/supermarkets-for-tourists/", "weekly", "0.9"),
    ("guides/", "weekly", "0.9"),
    ("planner/", "monthly", "0.7"),
    ("calculator/", "monthly", "0.7"),
    ("contact/", "monthly", "0.5"),
    ("privacy/", "monthly", "0.5"),
    ("terms/", "monthly", "0.5"),
    ("how-we-research/", "monthly", "0.6"),
    ("editorial-standards/", "monthly", "0.6"),
    ("affiliate-disclosure/", "monthly", "0.6"),
    ("about/", "monthly", "0.5"),
]

# Pages updated during current rollout; use fresher lastmod.
recent_lastmod_paths = {
    "guides/best-travel-booking-websites-uk/",
    "guides/cheap-all-inclusive-holidays-uk/",
    "guides/cheap-holidays-algarve-from-uk/",
    "guides/cheap-holidays-bulgaria-from-uk/",
    "guides/cheap-holidays-greece-from-uk/",
    "guides/cheap-holidays-italy-from-uk/",
    "guides/cheap-holidays-portugal-from-uk/",
    "guides/cheap-holidays-spain-from-uk/",
    "guides/cheap-holidays-tenerife-from-uk/",
    "guides/cheap-holidays-turkey-from-uk/",
    "guides/cheapest-holiday-destinations-from-uk-2026/",
    "guides/cheapest-holidays-under-500-uk/",
    "guides/cheapest-winter-sun-destinations-uk/",
}

current_money_lastmod_paths = {
    "make-money-for-travel/affiliate-marketing-for-travel-fund-uk.html",
    "make-money-for-travel/ai-tools-vs-side-hustles-for-travel.html",
    "make-money-for-travel/best-ai-tools-to-make-money-for-travel.html",
    "make-money-for-travel/best-ai-tools-to-make-money-online-2026-uk.html",
    "make-money-for-travel/best-side-hustles-uk-2026-ranked.html",
    "make-money-for-travel/content-writing-side-hustle-for-travel.html",
    "make-money-for-travel/delivery-apps-to-save-for-holiday-uk.html",
    "make-money-for-travel/earn-500-fast-uk-for-travel.html",
    "make-money-for-travel/freelance-jobs-for-travel-uk.html",
    "make-money-for-travel/freelancing-for-travel-income.html",
    "make-money-for-travel/how-to-make-500-for-travel-2026.html",
    "make-money-for-travel/how-to-make-money-for-travel-uk.html",
    "make-money-for-travel/how-to-make-money-online-uk-beginners-2026.html",
    "make-money-for-travel/make-money-fast-for-holiday-uk.html",
    "make-money-for-travel/make-money-online-uk-beginners-for-travel.html",
    "make-money-for-travel/no-experience-remote-work-for-travel-uk.html",
    "make-money-for-travel/online-tutoring-to-fund-travel-uk.html",
    "make-money-for-travel/passive-income-for-travel-beginners-uk.html",
    "make-money-for-travel/passive-income-ideas-for-travel-2026.html",
    "make-money-for-travel/pet-sitting-and-dog-walking-for-travel-money-uk.html",
    "make-money-for-travel/print-on-demand-for-travel-fund-uk.html",
    "make-money-for-travel/remote-jobs-to-fund-travel.html",
    "make-money-for-travel/remote-jobs-to-travel-the-world-uk.html",
    "make-money-for-travel/reselling-items-to-fund-travel-uk.html",
    "make-money-for-travel/sell-digital-products-for-travel-income-uk.html",
    "make-money-for-travel/side-hustles-to-fund-holidays-uk-2026.html",
    "make-money-for-travel/side-hustles-to-pay-for-holidays.html",
    "make-money-for-travel/side-hustles-vs-freelancing-for-travel.html",
    "make-money-for-travel/side-hustles-vs-passive-income-for-travel.html",
    "make-money-for-travel/social-media-management-for-travel-income-uk.html",
    "make-money-for-travel/virtual-assistant-work-for-travel-uk.html",
    "make-money-for-travel/weekend-side-hustles-for-travel-fund-uk.html",
}

# Get all guides
guides = []
for d in os.listdir("guides"):
    if os.path.isdir(os.path.join("guides", d)):
        path = f"guides/{d}/"
        if path not in focus_pages and d != "spain-budget-holidays":
            guides.append(path)

guides.sort()

money_pages = []
money_dir = "make-money-for-travel"
if os.path.isdir(money_dir):
    for name in os.listdir(money_dir):
        full = os.path.join(money_dir, name)
        if not os.path.isfile(full) or not name.endswith(".html"):
            continue
        if name == "index.html":
            continue
        money_pages.append(f"make-money-for-travel/{name}")

money_pages.sort()

video_pages = []
video_dir = "videos"
if os.path.isdir(video_dir):
    for name in os.listdir(video_dir):
        full = os.path.join(video_dir, name)
        if not os.path.isfile(full) or not name.endswith(".html"):
            continue
        if name == "index.html":
            continue
        video_pages.append(f"videos/{name}")

video_pages.sort()

taste_pages = []
taste_data_path = os.path.join("data", "taste-the-world-recipes.json")
if os.path.isfile(taste_data_path):
    with open(taste_data_path, encoding="utf-8") as f:
        taste_data = json.load(f)
    taste_pages.append("taste-the-world/")
    for cuisine in taste_data.get("cuisines", []):
        taste_pages.append(f"taste-the-world/{cuisine['slug']}/")
    for recipe in taste_data.get("recipes", []):
        taste_pages.append(f"taste-the-world/{recipe['cuisineSlug']}/{recipe['slug']}/")
elif os.path.isdir("taste-the-world"):
    for root, _, files in os.walk("taste-the-world"):
        if "index.html" not in files:
            continue
        rel = os.path.relpath(root, ".").replace(os.sep, "/")
        taste_pages.append(f"{rel}/")

taste_pages = sorted(set(taste_pages))

sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n'
sitemap += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n\n'

# Main pages
for path, freq, prio in pages:
    if path == "visit-uk/":
        lastmod = "2026-09-15"  # Reworked visitor planning hub.
    elif path in substantive_2026_10_17_lastmod_paths:
        lastmod = "2026-10-17"
    elif path in substantive_2026_09_08_lastmod_paths:
        lastmod = "2026-09-08"
    elif path in substantive_2026_09_05_lastmod_paths:
        lastmod = "2026-09-05"
    elif path in substantive_2026_08_28_lastmod_paths:
        lastmod = "2026-08-28"
    elif path in substantive_2026_08_25_lastmod_paths:
        lastmod = "2026-08-25"
    elif path in substantive_2026_08_24_lastmod_paths:
        lastmod = "2026-08-24"
    elif path in substantive_2026_08_18_lastmod_paths:
        lastmod = "2026-08-18"
    elif path in substantive_2026_08_12_lastmod_paths:
        lastmod = "2026-08-12"
    elif path in substantive_2026_08_11_lastmod_paths:
        lastmod = "2026-08-11"
    elif path in substantive_2026_08_04_lastmod_paths:
        lastmod = "2026-08-04"
    elif path in substantive_2026_07_28_lastmod_paths:
        lastmod = "2026-07-28"
    else:
        lastmod = "2026-06-23" if path in current_sprint_lastmod_paths else "2026-03-24"
    lastmod = resolved_lastmod(path, lastmod)
    sitemap += f'<url>\n<loc>{base_url}/{path}</loc>\n<lastmod>{lastmod}</lastmod>\n<changefreq>{freq}</changefreq>\n<priority>{prio}</priority>\n</url>\n\n'

# Focus pages
for path in focus_pages:
    if path in substantive_2026_10_17_lastmod_paths:
        lastmod = "2026-10-17"
    elif path in substantive_2026_09_08_lastmod_paths:
        lastmod = "2026-09-08"
    elif path in substantive_2026_09_05_lastmod_paths:
        lastmod = "2026-09-05"
    elif path in substantive_2026_08_28_lastmod_paths:
        lastmod = "2026-08-28"
    elif path in substantive_2026_08_25_lastmod_paths:
        lastmod = "2026-08-25"
    elif path in substantive_2026_08_18_lastmod_paths:
        lastmod = "2026-08-18"
    elif path in substantive_2026_08_12_lastmod_paths:
        lastmod = "2026-08-12"
    elif path in substantive_2026_08_11_lastmod_paths:
        lastmod = "2026-08-11"
    elif path in substantive_2026_08_04_lastmod_paths:
        lastmod = "2026-08-04"
    else:
        lastmod = "2026-06-23" if path in current_sprint_lastmod_paths else ("2026-04-20" if path in recent_lastmod_paths else "2026-03-24")
    lastmod = resolved_lastmod(path, lastmod)
    sitemap += f'<url>\n<loc>{base_url}/{path}</loc>\n<lastmod>{lastmod}</lastmod>\n<changefreq>weekly</changefreq>\n<priority>0.9</priority>\n</url>\n\n'

# Other guides
for path in guides:
    if path in substantive_2026_10_17_lastmod_paths:
        lastmod = "2026-10-17"
    elif path in substantive_2026_09_08_lastmod_paths:
        lastmod = "2026-09-08"
    elif path in substantive_2026_09_05_lastmod_paths:
        lastmod = "2026-09-05"
    elif path in substantive_2026_08_28_lastmod_paths:
        lastmod = "2026-08-28"
    elif path in substantive_2026_08_25_lastmod_paths:
        lastmod = "2026-08-25"
    elif path in substantive_2026_08_18_lastmod_paths:
        lastmod = "2026-08-18"
    elif path in substantive_2026_08_12_lastmod_paths:
        lastmod = "2026-08-12"
    elif path in substantive_2026_08_11_lastmod_paths:
        lastmod = "2026-08-11"
    elif path in substantive_2026_08_04_lastmod_paths:
        lastmod = "2026-08-04"
    else:
        lastmod = "2026-06-23" if path in current_sprint_lastmod_paths else ("2026-04-20" if path in recent_lastmod_paths else "2026-03-17")
    lastmod = resolved_lastmod(path, lastmod)
    sitemap += f'<url>\n<loc>{base_url}/{path}</loc>\n<lastmod>{lastmod}</lastmod>\n<changefreq>weekly</changefreq>\n<priority>0.8</priority>\n</url>\n\n'

# The income, recipe and related video libraries remain publicly accessible,
# but they are intentionally noindex and therefore excluded from this sitemap.

sitemap += '</urlset>\n'

with open("sitemap.xml", "w") as f:
    f.write(sitemap)
