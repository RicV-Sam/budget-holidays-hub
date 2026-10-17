import argparse
import json
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse


BASE_URL = "https://budgetholidayshub.com"
DEFAULT_ROOT = Path(__file__).resolve().parents[1]
IGNORED_DIRS = {".git", "_site", "test-results"}
PUBLIC_PLACEHOLDER_PATTERNS = (
    "monetization-placeholder",
    "future adsense",
    "future sponsor",
    "future ad placement",
)
BLOCKED_SCRIPT_PATTERNS = (
    "emrld.ltd",
    "ntewmte2.js",
    "data-noptimize",
)


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""
        self._in_title = False
        self.description = None
        self.canonical = None
        self.robots = ""
        self.h1_count = 0
        self.image_count = 0
        self.images_missing_alt = 0
        self.images_placeholder_alt = 0
        self.images_missing_dimensions = 0
        self.json_ld = []
        self._in_json_ld = False
        self._json_ld_buffer = ""
        self.hrefs = []
        self.external_links_missing_rel = 0
        self.placeholder_hrefs = 0
        self.has_site_nav = False
        self.has_site_footer = False

    def handle_starttag(self, tag, attrs):
        attr = {key.lower(): value for key, value in attrs}
        class_name = attr.get("class") or ""

        if tag == "title":
            self._in_title = True
        elif tag == "meta" and (attr.get("name") or "").lower() == "description":
            self.description = attr.get("content") or ""
        elif tag == "meta" and (attr.get("name") or "").lower() == "robots":
            self.robots = attr.get("content") or ""
        elif tag == "link" and (attr.get("rel") or "").lower() == "canonical":
            self.canonical = attr.get("href") or ""
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "img":
            self.image_count += 1
            if "alt" not in attr:
                self.images_missing_alt += 1
            elif "placeholder" in (attr.get("alt") or "").lower():
                self.images_placeholder_alt += 1
            if (attr.get("src") or "").startswith("/assets/images/") and (
                "width" not in attr or "height" not in attr
            ):
                self.images_missing_dimensions += 1
        elif tag == "script" and (attr.get("type") or "").lower() == "application/ld+json":
            self._in_json_ld = True
            self._json_ld_buffer = ""
        elif tag == "a" and attr.get("href"):
            href = attr["href"]
            self.hrefs.append(href)
            if href.strip() == "#":
                self.placeholder_hrefs += 1
            parsed_href = urlparse(href)
            if parsed_href.scheme in {"http", "https"} and parsed_href.netloc and parsed_href.netloc != urlparse(BASE_URL).netloc:
                if not (attr.get("rel") or "").strip():
                    self.external_links_missing_rel += 1

        if tag == "nav" and "site-nav" in class_name:
            self.has_site_nav = True
        elif tag == "footer" and "site-footer" in class_name:
            self.has_site_footer = True

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._in_json_ld:
            self._json_ld_buffer += data

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "script" and self._in_json_ld:
            self.json_ld.append(self._json_ld_buffer.strip())
            self._in_json_ld = False


def html_files(root):
    for path in root.rglob("*.html"):
        # An explicitly selected _site root is the artifact to audit, not an
        # ignored descendant of the repository currently being traversed.
        if any(part in IGNORED_DIRS for part in path.relative_to(root).parts):
            continue
        yield path


def path_to_url_path(root, path):
    rel = "/" + path.relative_to(root).as_posix()
    if rel == "/index.html":
        return "/"
    if rel.endswith("/index.html"):
        return rel[:-10]
    return rel


def load_page(path):
    parser = PageParser()
    parser.feed(path.read_text(encoding="utf-8", errors="ignore"))
    return parser


def is_noindex(page):
    return "noindex" in page.robots.lower()


def canonical_url_for_path(url_path):
    if url_path == "/":
        return BASE_URL + "/"
    return BASE_URL + url_path


def internal_target(root, href):
    if href.startswith(("http://", "https://", "mailto:", "tel:", "#")):
        return None
    if not href.startswith("/"):
        return None

    clean = href.split("#", 1)[0].split("?", 1)[0]
    if not clean:
        return None

    if clean.endswith("/"):
        return root / clean.strip("/") / "index.html"
    return root / clean.strip("/")


def load_sitemap(root):
    sitemap_path = root / "sitemap.xml"
    if not sitemap_path.exists():
        return set()
    text = sitemap_path.read_text(encoding="utf-8", errors="ignore")
    locs = re.findall(r"<loc>(.*?)</loc>", text)
    paths = set()
    for loc in locs:
        parsed = urlparse(loc)
        if loc.startswith(BASE_URL):
            paths.add(parsed.path or "/")
    return paths


def load_sitemap_lastmods(root):
    sitemap_path = root / "sitemap.xml"
    if not sitemap_path.exists():
        return {}
    text = sitemap_path.read_text(encoding="utf-8", errors="ignore")
    records = {}
    for block in re.findall(r"<url>(.*?)</url>", text, flags=re.I | re.S):
        loc_match = re.search(r"<loc>(.*?)</loc>", block, flags=re.I | re.S)
        lastmod_match = re.search(r"<lastmod>(.*?)</lastmod>", block, flags=re.I | re.S)
        if not loc_match or not lastmod_match:
            continue
        loc = loc_match.group(1).strip()
        if not loc.startswith(BASE_URL):
            continue
        records[urlparse(loc).path or "/"] = lastmod_match.group(1).strip()
    return records


def article_date_modified(raw_json):
    def find_article(value):
        if isinstance(value, dict):
            page_type = value.get("@type")
            if page_type == "Article" or (
                isinstance(page_type, list) and "Article" in page_type
            ):
                return value.get("dateModified")
            for child in value.values():
                result = find_article(child)
                if result:
                    return result
        elif isinstance(value, list):
            for child in value:
                result = find_article(child)
                if result:
                    return result
        return None

    try:
        return find_article(json.loads(raw_json))
    except json.JSONDecodeError:
        return None


def check_video_oembed(video_id, timeout=20):
    url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return response.status == 200


def audit(root, check_videos=False):
    pages = {}
    for path in html_files(root):
        url_path = path_to_url_path(root, path)
        pages[url_path] = (path, load_page(path))

    issues = []
    public_pages = set()
    noindex_pages = set()

    for url_path, (path, page) in pages.items():
        rel = path.relative_to(root).as_posix()
        noindex = is_noindex(page)
        if noindex:
            noindex_pages.add(url_path)
        else:
            public_pages.add(url_path)

        if noindex:
            continue

        if not page.title.strip():
            issues.append(("metadata", rel, "Missing <title>."))
        if not page.description:
            issues.append(("metadata", rel, "Missing meta description."))
        if not page.canonical:
            issues.append(("metadata", rel, "Missing canonical URL."))
        elif page.canonical.rstrip("/") != canonical_url_for_path(url_path).rstrip("/"):
            expected = canonical_url_for_path(url_path)
            issues.append(("metadata", rel, f"Canonical should be {expected}, found {page.canonical}."))
        if page.h1_count != 1:
            issues.append(("content", rel, f"Expected exactly one H1, found {page.h1_count}."))
        if page.images_missing_alt:
            issues.append(("accessibility", rel, f"{page.images_missing_alt} image(s) missing alt text."))
        if page.images_placeholder_alt:
            issues.append(("accessibility", rel, f"{page.images_placeholder_alt} image(s) use placeholder alt text."))
        if page.images_missing_dimensions:
            issues.append(("performance", rel, f"{page.images_missing_dimensions} image(s) missing width/height dimensions."))
        if page.placeholder_hrefs:
            issues.append(("links", rel, f"{page.placeholder_hrefs} placeholder href=\"#\" link(s) on public page."))
        if page.external_links_missing_rel:
            issues.append(("links", rel, f"{page.external_links_missing_rel} external link(s) missing rel attribute."))
        raw_html = path.read_text(encoding="utf-8", errors="ignore").lower()
        if any(pattern in raw_html for pattern in PUBLIC_PLACEHOLDER_PATTERNS):
            issues.append(("content", rel, "Public page contains unresolved monetisation placeholder copy."))
        if any(pattern in raw_html for pattern in BLOCKED_SCRIPT_PATTERNS):
            issues.append(("performance", rel, "Public page contains blocked third-party script markup."))

        for raw_json in page.json_ld:
            try:
                json.loads(raw_json)
            except json.JSONDecodeError as exc:
                issues.append(("schema", rel, f"Invalid JSON-LD: {exc}."))

        if url_path.startswith("/make-money-for-travel/") and url_path != "/make-money-for-travel/":
            if not page.has_site_nav:
                issues.append(("ui", rel, "Money page missing shared site nav."))
            if not page.has_site_footer:
                issues.append(("ui", rel, "Money page missing shared site footer."))
            if not page.json_ld:
                issues.append(("schema", rel, "Money page missing JSON-LD."))

    sitemap_paths = load_sitemap(root)
    sitemap_lastmods = load_sitemap_lastmods(root)
    for url_path in sorted(public_pages - sitemap_paths):
        if url_path.startswith("/templates/"):
            continue
        issues.append(("sitemap", url_path, "Public indexable page is missing from sitemap.xml."))
    for url_path in sorted(sitemap_paths - public_pages):
        issues.append(("sitemap", url_path, "Sitemap URL is missing or points to a noindex page."))

    for url_path, (path, page) in pages.items():
        if is_noindex(page) or url_path not in sitemap_lastmods:
            continue
        dates = [article_date_modified(raw_json) for raw_json in page.json_ld]
        date_modified = next((value for value in dates if value), None)
        if not date_modified:
            continue
        article_date = str(date_modified)[:10]
        sitemap_date = sitemap_lastmods[url_path][:10]
        if article_date != sitemap_date:
            rel = path.relative_to(root).as_posix()
            issues.append(
                (
                    "sitemap",
                    rel,
                    f"Sitemap lastmod {sitemap_date} does not match Article dateModified {article_date}.",
                )
            )

    for source_url, (source_path, page) in pages.items():
        if is_noindex(page):
            continue
        for href in page.hrefs:
            target = internal_target(root, href)
            if target and not target.exists():
                rel = source_path.relative_to(root).as_posix()
                issues.append(("links", rel, f"Broken internal link: {href}"))
                continue
            if target and target.exists():
                target_url = path_to_url_path(root, target)
                if target_url in noindex_pages:
                    rel = source_path.relative_to(root).as_posix()
                    issues.append(("links", rel, f"Internal link points to noindex page: {href}"))

    inlinks = {url_path: set() for url_path in pages}
    for source_url, (_, page) in pages.items():
        if is_noindex(page):
            continue
        for href in page.hrefs:
            if href.startswith("/") and not href.startswith("//"):
                clean = href.split("#", 1)[0].split("?", 1)[0]
                if clean in inlinks:
                    inlinks[clean].add(source_url)

    for url_path in sorted(public_pages):
        if url_path.startswith("/make-money-for-travel/") and url_path != "/make-money-for-travel/":
            if len(inlinks.get(url_path, set())) < 2:
                issues.append(("links", url_path, "Money page has fewer than 2 internal inlinks."))

    video_ids = set()
    for _, (path, _) in pages.items():
        text = path.read_text(encoding="utf-8", errors="ignore")
        video_ids.update(re.findall(r"youtube\.com/embed/([A-Za-z0-9_-]{11})", text))

    video_results = []
    if check_videos:
        for video_id in sorted(video_ids):
            try:
                ok = check_video_oembed(video_id)
            except Exception as exc:  # Network failures should be visible in audit output.
                ok = False
                issues.append(("video", video_id, f"oEmbed validation failed: {exc}"))
            video_results.append((video_id, ok))
            if not ok:
                issues.append(("video", video_id, "oEmbed returned a non-OK response."))

    return {
        "pages_checked": len(pages),
        "public_pages": len(public_pages),
        "noindex_pages": len(noindex_pages),
        "sitemap_urls": len(sitemap_paths),
        "videos_found": len(video_ids),
        "video_results": video_results,
        "issues": issues,
    }


def main():
    parser = argparse.ArgumentParser(description="Run local SEO and crawlability checks.")
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="Repository root. Defaults to this repo.")
    parser.add_argument("--check-videos", action="store_true", help="Validate YouTube embeds via oEmbed.")
    args = parser.parse_args()

    result = audit(Path(args.root).resolve(), check_videos=args.check_videos)
    print(f"Pages checked: {result['pages_checked']}")
    print(f"Public pages: {result['public_pages']}")
    print(f"Noindex pages: {result['noindex_pages']}")
    print(f"Sitemap URLs: {result['sitemap_urls']}")
    print(f"YouTube embeds found: {result['videos_found']}")
    if result["video_results"]:
        for video_id, ok in result["video_results"]:
            status = "OK" if ok else "FAIL"
            print(f"Video oEmbed {status}: {video_id}")

    if result["issues"]:
        print("\nIssues:")
        for category, location, message in result["issues"]:
            print(f"- [{category}] {location}: {message}")
        return 1

    print("\nSEO audit passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
