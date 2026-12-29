"""Shared helpers for the SEO skills. Python 3.8+ standard library only, nothing to install."""
import gzip
import json
import re
import socket
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

UA = "Mozilla/5.0 (compatible; SiteCheckup/1.0; run by the site owner)"
MAX_BYTES = 4_000_000
SKIP_EXT = re.compile(
    r"\.(xml|txt|pdf|mp4|mov|webm|mp3|wav|jpe?g|png|gif|webp|avif|svg|ico|json|js|mjs|css|woff2?|ttf|zip|gz|dmg|exe|docx?|xlsx?|pptx?|csv|ics|rss|atom)$",
    re.I,
)


def _context():
    ctx = ssl.create_default_context()
    if not ctx.get_ca_certs():
        for path in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt"):
            try:
                ctx.load_verify_locations(path)
                break
            except (OSError, ssl.SSLError):
                continue
    return ctx


CTX = _context()


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


_opener = urllib.request.build_opener(_NoRedirect, urllib.request.HTTPSHandler(context=CTX))


def _once(url, ua, timeout, method="GET"):
    """One request, no redirects followed. Returns (status, headers dict, body bytes, error)."""
    req = urllib.request.Request(
        quote_url(url), method=method, headers={"User-Agent": ua, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8", "Accept-Encoding": "gzip"}
    )
    try:
        with _opener.open(req, timeout=timeout) as r:
            return r.status, _headers(r), _body(r), None
    except urllib.error.HTTPError as e:
        try:
            body = _body(e)
        except Exception:
            body = b""
        return e.code, _headers(e), body, None
    except (urllib.error.URLError, socket.timeout, ssl.SSLError, ConnectionError, OSError, ValueError) as e:
        return 0, {}, b"", str(getattr(e, "reason", e))[:160]
    except Exception as e:  # a malformed reply from a server must never stop the whole run
        return 0, {}, b"", type(e).__name__ + ": " + str(e)[:120]


def _headers(r):
    out = {}
    for k, v in r.headers.items():
        k = k.lower()
        out[k] = out[k] + ", " + v if k in out else v
    return out


def _body(r):
    raw = r.read(MAX_BYTES)
    if r.headers.get("Content-Encoding", "").lower() == "gzip":
        try:
            raw = gzip.decompress(raw)
        except (OSError, EOFError):
            pass
    return raw


def quote_url(url):
    p = urllib.parse.urlsplit(url)
    try:
        host = p.netloc.encode("idna").decode() if not p.netloc.isascii() else p.netloc
    except UnicodeError:
        host = p.netloc
    path = urllib.parse.quote(p.path or "/", safe="/%:@!$&'()*+,;=~-._")
    query = urllib.parse.quote(p.query, safe="/%:@!$&'()*+,;=~-._?")
    return urllib.parse.urlunsplit((p.scheme, host, path, query, ""))


def fetch(url, ua=UA, timeout=15, retries=1, method="GET"):
    """Fetch a URL and follow redirects by hand so every hop is recorded."""
    hops, current, started = [], url, time.time()
    for _ in range(10):
        status, headers, body, err = _once(current, ua, timeout, method)
        tries = 0
        while tries < retries and (status == 0 or status in (429, 500, 502, 503, 504)):
            time.sleep(1.5 * (tries + 1))
            status, headers, body, err = _once(current, ua, timeout, method)
            tries += 1
        loc = headers.get("location")
        if status in (301, 302, 303, 307, 308) and loc:
            nxt = urllib.parse.urljoin(current, loc).split("#")[0]
            hops.append({"url": current, "status": status, "to": nxt})
            if nxt in [h["url"] for h in hops]:
                return {"url": url, "final": nxt, "status": 0, "headers": headers, "body": b"", "hops": hops, "error": "redirect loop", "secs": time.time() - started}
            current = nxt
            continue
        return {"url": url, "final": current, "status": status, "headers": headers, "body": body, "hops": hops, "error": err, "secs": time.time() - started}
    return {"url": url, "final": current, "status": 0, "headers": {}, "body": b"", "hops": hops, "error": "too many redirects", "secs": time.time() - started}


def cloud_block(res):
    """True when the cloud space Claude runs in isn't allowed to open this site yet. That's not the website's doing."""
    if "host_not_allowed" in res["headers"].get("x-deny-reason", ""):
        return True
    return res["status"] == 0 and bool(re.search(r"tunnel connection failed: 403|host_not_allowed", str(res["error"]), re.I))


CLOUD_NOTE = "NOT ALLOWED YET: this cloud space can't open %s. Nothing is wrong with the website. See 'If the cloud can't open the site' in the seo-checkup SKILL.md."


def text_of(res):
    ctype = res["headers"].get("content-type", "")
    m = re.search(r"charset=([\w-]+)", ctype, re.I)
    enc = m.group(1) if m else None
    if not enc:
        m = re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", res["body"][:3000], re.I)
        enc = m.group(1).decode() if m else "utf-8"
    try:
        return res["body"].decode(enc, "replace")
    except LookupError:
        return res["body"].decode("utf-8", "replace")


def is_html(res):
    c = res["headers"].get("content-type", "").lower()
    return "html" in c or (not c and res["body"][:200].lstrip().lower().startswith((b"<!doctype", b"<html")))


def clean(url):
    """Drop the fragment and tracking parameters; keep everything else as it is."""
    p = urllib.parse.urlsplit(url)
    q = [(k, v) for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True) if not re.match(r"(utm_|gclid|fbclid|mc_|ref$|srsltid)", k)]
    return urllib.parse.urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path or "/", urllib.parse.urlencode(q), ""))


def key(url):
    """The same page with or without a trailing slash or default port gets the same key."""
    p = urllib.parse.urlsplit(clean(url))
    host = re.sub(r":(80|443)$", "", p.netloc)
    path = urllib.parse.unquote(p.path)
    path = path.rstrip("/") or "/"
    return host + path + ("?" + p.query if p.query else "")


def path_id(url):
    """Short, stable name for a page, used inside finding IDs."""
    p = urllib.parse.urlsplit(clean(url))
    path = urllib.parse.unquote(p.path).rstrip("/") or "/"
    return path + ("?" + p.query if p.query else "")


def bare(host):
    host = host.lower().split(":")[0]
    return host[4:] if host.startswith("www.") else host


class Page(HTMLParser):
    """Pulls the parts that matter for search out of one page."""

    HIDE = {"script", "style", "noscript", "template", "svg", "iframe", "object"}

    def __init__(self, url, html):
        super().__init__(convert_charrefs=True)
        self.url = self.base = url
        self.titles, self.desc, self.robots, self.canonicals = [], [], [], []
        self.h1, self.h2, self.links, self.images, self.jsonld = [], [], [], [], []
        self.og, self.lang, self.viewport, self.refresh = {}, "", "", ""
        self.nosnippet_attr = False
        self.forms = 0
        self._stack, self._words, self._buf, self._grab = [], [], None, None
        self._link, self._ld = None, None
        try:
            self.feed(html)
            self.close()
        except Exception:
            pass
        self.text = re.sub(r"\s+", " ", " ".join(self._words)).strip()
        self.words = len(self.text.split())

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        hidden = bool(self._stack)
        if tag in self.HIDE:
            if tag == "script" and a.get("type", "").lower().strip() == "application/ld+json":
                self._ld = []
            self._stack.append(tag)
            return
        if hidden and self._stack[-1] != "noscript":
            return
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "base" and a.get("href"):
            self.base = urllib.parse.urljoin(self.url, a["href"])
        elif tag == "meta":
            name = (a.get("name") or a.get("property") or "").lower()
            content = a.get("content", "").strip()
            if name == "description":
                self.desc.append(content)
            elif name in ("robots", "googlebot"):
                self.robots.append(content.lower())
            elif name == "viewport":
                self.viewport = content
            elif name.startswith("og:"):
                self.og[name] = content
            if a.get("http-equiv", "").lower() == "refresh":
                self.refresh = content
        elif tag == "link":
            if "canonical" in a.get("rel", "").lower().split() and a.get("href"):
                self.canonicals.append(urllib.parse.urljoin(self.base, a["href"].strip()))
        elif hidden:
            return
        elif tag in ("title", "h1", "h2"):
            self._grab, self._buf = tag, []
        elif tag == "a" and "href" in a:
            self._link = {"href": a["href"].strip(), "text": [], "rel": a.get("rel", "").lower()}
            if a.get("aria-label"):
                self._link["text"].append(a["aria-label"])
        elif tag == "img":
            self.images.append({"src": a.get("src") or a.get("data-src", ""), "alt": a.get("alt"), "deco": a.get("role") == "presentation" or a.get("aria-hidden") == "true"})
            if a.get("alt"):
                if self._buf is not None:
                    self._buf.append(a["alt"])
                if self._link:
                    self._link["text"].append(a["alt"])
        elif tag == "form":
            self.forms += 1
        if "data-nosnippet" in a:
            self.nosnippet_attr = True

    def handle_startendtag(self, tag, attrs):
        if tag not in self.HIDE:
            self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if self._stack:
            if tag == self._stack[-1]:
                self._stack.pop()
                if tag == "script" and self._ld is not None:
                    self.jsonld.append("".join(self._ld))
                    self._ld = None
            return
        if tag == self._grab:
            val = re.sub(r"\s+", " ", "".join(self._buf)).strip()
            {"title": self.titles, "h1": self.h1, "h2": self.h2}[tag].append(val)
            self._grab = self._buf = None
        elif tag == "a" and self._link:
            self._link["text"] = re.sub(r"\s+", " ", " ".join(self._link["text"])).strip()
            self.links.append(self._link)
            self._link = None

    def handle_data(self, data):
        if self._stack:
            if self._ld is not None:
                self._ld.append(data)
            return
        if self._buf is not None:
            self._buf.append(data)
        if self._grab != "title":
            if data.strip():
                self._words.append(data.strip())
            if self._link is not None:
                self._link["text"].append(data)

    @property
    def title(self):
        return self.titles[0] if self.titles else ""

    @property
    def description(self):
        return self.desc[0] if self.desc else ""

    def absolute(self, href):
        if not href or href.startswith("#") or re.match(r"(mailto|tel|sms|javascript|data|whatsapp|blob):", href, re.I):
            return None
        try:
            u = urllib.parse.urljoin(self.base, href)
            p = urllib.parse.urlsplit(u)
        except ValueError:
            return None
        return clean(u) if p.scheme in ("http", "https") and p.netloc else None


def directives(page, headers):
    """Every robots rule on the page and in its headers, as one set."""
    out = set()
    for blob in page.robots if page else []:
        out |= {x.strip() for x in blob.split(",") if x.strip()}
    for part in headers.get("x-robots-tag", "").lower().split(","):
        part = part.strip()
        m = re.match(r"([a-z-]+)\s*:\s*(.+)", part)
        if m and m.group(1) not in ("max-snippet", "max-image-preview", "max-video-preview", "unavailable_after"):
            if m.group(1) != "googlebot":
                continue
            part = m.group(2)
        if part:
            out.add(part)
    if "none" in out:
        out |= {"noindex", "nofollow"}
    return out


def schema_items(page):
    """Returns (list of typed items, list of broken blocks)."""
    items, broken = [], []

    def walk(o):
        if isinstance(o, dict):
            if o.get("@type"):
                items.append(o)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    for raw in page.jsonld:
        try:
            walk(json.loads(raw.strip().rstrip(";"), strict=False))
        except ValueError as e:
            if raw.strip():
                broken.append(str(e)[:120])
    return items, broken


def types_of(item):
    t = item.get("@type")
    return [str(x) for x in t] if isinstance(t, list) else [str(t)]


class Robots:
    """robots.txt the way Google reads it: longest matching rule wins, allow wins a tie."""

    def __init__(self, text):
        self.groups, self.sitemaps = [], []
        agents, rules, open_agents = [], [], True
        for line in text.splitlines():
            line = line.split("#")[0].strip().lstrip("\ufeff")
            if ":" not in line:
                continue
            k, v = (x.strip() for x in line.split(":", 1))
            k = k.lower()
            if k == "sitemap":
                self.sitemaps.append(v)
            elif k == "user-agent":
                if not open_agents:
                    self.groups.append((agents, rules))
                    agents, rules = [], []
                agents.append(v.lower())
                open_agents = True
            elif k in ("allow", "disallow"):
                open_agents = False
                if agents and v:
                    rules.append((k == "allow", v))
        if agents:
            self.groups.append((agents, rules))

    def rules_for(self, bot):
        bot = bot.lower()
        named = [r for a, r in self.groups if bot in a]
        if not named:
            named = [r for a, r in self.groups if "*" in a]
        return [x for r in named for x in r]

    def allowed(self, bot, url):
        p = urllib.parse.urlsplit(url)
        path = urllib.parse.unquote(p.path or "/") + ("?" + p.query if p.query else "")
        best, ok = -1, True
        for allow, pat in self.rules_for(bot):
            rx = re.escape(urllib.parse.unquote(pat)).replace(r"\*", ".*")
            if rx.endswith(r"\$"):
                rx = rx[:-2] + "$"
            if re.match(rx, path):
                if len(pat) > best or (len(pat) == best and allow):
                    best, ok = len(pat), allow
        return ok


def read_sitemaps(origin, robots, limit=20):
    """Returns (page URLs, sitemap files read, problems)."""
    queue = list(dict.fromkeys(urllib.parse.urljoin(origin + "/", s) for s in robots.sitemaps))
    declared = bool(queue)
    if not queue:
        queue = [origin + p for p in ("/sitemap.xml", "/sitemap_index.xml", "/wp-sitemap.xml", "/sitemap-index.xml")]
    pages, files, problems, seen = [], [], [], set()
    while queue and len(files) < limit:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        res = fetch(sm, timeout=20)
        body = res["body"]
        if body[:2] == b"\x1f\x8b":
            try:
                body = gzip.decompress(body)
            except (OSError, EOFError):
                body = b""
        txt = body.decode("utf-8", "replace")
        if res["status"] != 200 or not re.search(r"<(\w+:)?(urlset|sitemapindex)", txt):
            if declared:
                problems.append({"url": sm, "status": res["status"], "error": res["error"]})
            continue
        files.append(sm)
        locs = [l.strip().replace("&amp;", "&") for l in re.findall(r"<(?!image:|video:|news:)(?:\w+:)?loc>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</(?:\w+:)?loc>", txt, re.S)]
        if re.search(r"<(\w+:)?sitemapindex", txt):
            queue += locs
        else:
            pages += locs
            if not declared:
                queue = [q for q in queue if q in locs]
    return list(dict.fromkeys(pages)), files, problems
