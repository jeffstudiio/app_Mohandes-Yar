#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اسکرپر اخبار نظام مهندسی از inbr.ir → db/news.json (V3.1)

راهبردها به ترتیب:
  1) RSS خود سایت (inbr.ir/feed/ و مسیرهای رایج دیگر) — دقیق‌ترین
  2) صفحهٔ اصلی HTML — استخراج عمومی لینک تیترها
  3) Google News RSS با site:inbr.ir — تیترهای «Untitled» فیلتر می‌شوند
  4) Bing News RSS «سازمان نظام مهندسی» — اخبار تازهٔ حوزهٔ نظام مهندسی از خبرگزاری‌ها
     (وقتی CDN سایت درخواست‌های دیتاسنتر را بلاک می‌کند؛ لینک واقعی از پارامتر url= استخراج می‌شود)

هرگز fail نمی‌شود: اگر هیچ راهبردی جواب نداد، db/news.json قبلی دست‌نخورده می‌ماند
(تا ربات روزانه کامیت خالی نسازد و اپ هم بدون خبر نماند).
"""
import json
import re
import sys
import time
import email.utils
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "db" / "news.json"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)
SITE = "https://inbr.ir/"
FEEDS = [
    "https://inbr.ir/feed/",
    "https://inbr.ir/rss/",
    "https://inbr.ir/rss.xml",
    "https://inbr.ir/index.xml",
    "https://inbr.ir/feed.xml",
]
GN_FEED = "https://news.google.com/rss/search?q=site:inbr.ir&hl=fa&gl=IR&ceid=IR:fa"
BING_FEED = "https://www.bing.com/news/search?q=%D8%B3%D8%A7%D8%B2%D9%85%D8%A7%D9%86+%D9%86%D8%B8%D8%A7%D9%85+%D9%85%D9%87%D9%86%D8%AF%D8%B3%DB%8C&format=RSS&setmkt=fa-IR"

# لینک‌های ناوبری/غیرمقاله‌ای که نباید خبر حساب شوند
NAV_HINTS = re.compile(
    r"(خانه|تماس|درباره|ورود|ثبت[-_ ]?نام|عضویت|آرشیو|جستجو|category|tag|page|"
    r"login|register|contact|about|search|feed|#|mailto|facebook|telegram|instagram|"
    r"twitter|whatsapp|aparat|\.pdf|\.jpg|\.png|\.zip)",
    re.I,
)


def http_get(url: str, timeout: int = 30) -> str | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "fa-IR,fa;q=0.9,en;q=0.8"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
        for enc in ("utf-8",):
            try:
                return data.decode(enc)
            except UnicodeDecodeError:
                continue
        return data.decode("utf-8", errors="replace")
    except Exception as e:  # noqa: BLE001 — اسکرپر نباید کِرَش کند
        print(f"[gen_news] GET {url} failed: {e}", file=sys.stderr)
        return None


def parse_pubdate(s: str | None) -> int | None:
    """epoch ms از رشتهٔ تاریخ RSS (RFC822) یا ISO"""
    if not s:
        return None
    s = s.strip()
    try:
        dt = email.utils.parsedate_to_datetime(s)
        if dt is not None:
            return int(dt.timestamp() * 1000)
    except Exception:
        pass
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return int(dt.timestamp() * 1000)
    except Exception:
        return None


def clean_title(t: str) -> str:
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    # تیترهای Google News با « - منبع» تمام می‌شوند — منبع را جدا می‌کنیم
    t = re.sub(r"\s+-\s+[^-]{2,40}$", "", t)
    return t


class TitleLinkParser(HTMLParser):
    """استخراج عمومی جفت (لینک، تیتر) از <a>های داخل تیترها (h1-h6/article) — بدون وابستگی بیرونی"""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.head_depth = 0  # عمق تودرتویی تگ تیتر فعلی
        self.cur_href: str | None = None
        self.cur_text: list[str] = []
        self.items: list[tuple[str, str]] = []

    def handle_starttag(self, tag, attrs):
        if tag in ("h1", "h2", "h3", "h4"):
            self.head_depth += 1
        elif tag == "a" and self.head_depth > 0:
            href = dict(attrs).get("href")
            if href and not NAV_HINTS.search(href):
                self.cur_href = href if href.startswith("http") else None
                self.cur_text = []

    def handle_endtag(self, tag):
        if tag in ("h1", "h2", "h3", "h4") and self.head_depth > 0:
            self.head_depth -= 1
        elif tag == "a" and self.cur_href is not None:
            text = "".join(self.cur_text).strip()
            if len(text) >= 25:  # تیتر واقعی، نه «بیشتر»
                self.items.append((clean_title(text), self.cur_href))
            self.cur_href = None
            self.cur_text = []

    def handle_data(self, data):
        if self.cur_href is not None:
            self.cur_text.append(data)


def from_site_rss() -> list[dict]:
    items: list[dict] = []
    for feed in FEEDS:
        xml = http_get(feed, timeout=25)
        if not xml or "<item" not in xml and "<entry" not in xml:
            continue
        for block in re.findall(r"<(?:item|entry)[\s\S]*?</(?:item|entry)>", xml)[:20]:
            title = re.search(r"<title>(?:<!\[CDATA\[)?([\s\S]*?)(?:\]\]>)?</title>", block)
            link = re.search(r"<link[^>]*>(?:<!\[CDATA\[)?([\s\S]*?)(?:\]\]>)?</link>", block) or re.search(
                r"<link[^>]*href=[\"']([^\"']+)", block
            )
            pub = re.search(r"<(?:pubDate|published|updated)>([\s\S]*?)</", block)
            if not (title and link):
                continue
            t = clean_title(title.group(1))
            l = link.group(1).strip().split()[0]
            if not t or len(t) < 12 or not l.startswith("http"):
                continue
            items.append({"title": t, "link": l, "ts": parse_pubdate(pub.group(1) if pub else None), "src": "inbr.ir"})
        if items:
            print(f"[gen_news] site RSS ok via {feed}: {len(items)} items")
            break
    return items


def from_homepage() -> list[dict]:
    html = http_get(SITE)
    if not html:
        return []
    parser = TitleLinkParser()
    try:
        parser.feed(html)
    except Exception:
        pass
    seen: set[str] = set()
    items: list[dict] = []
    for t, l in parser.items:
        key = l.rstrip("/")
        if key in seen:
            continue
        seen.add(key)
        items.append({"title": t, "link": l, "ts": None, "src": "inbr.ir"})
    print(f"[gen_news] homepage parse: {len(items)} items")
    return items


def from_google_news() -> list[dict]:
    xml = http_get(GN_FEED)
    if not xml or "<item" not in xml:
        return []
    items: list[dict] = []
    for block in re.findall(r"<item>[\s\S]*?</item>", xml)[:20]:
        title = re.search(r"<title>([\s\S]*?)</title>", block)
        link = re.search(r"<link>([\s\S]*?)</link>", block)
        pub = re.search(r"<pubDate>([\s\S]*?)</pubDate>", block)
        if not (title and link):
            continue
        t = clean_title(title.group(1))
        if len(t) < 12 or t.lower() == "untitled":  # تیترهای بی‌عنوانِ سایتِ منبع — بی‌ارزش
            continue
        items.append({"title": t, "link": link.group(1).strip(), "ts": parse_pubdate(pub.group(1) if pub else None), "src": "inbr.ir"})
    print(f"[gen_news] google news fallback: {len(items)} items")
    return items


def bing_real_url(bing_link: str) -> str:
    """لینک واقعی مقاله از پارامتر url= لینک ریدایرکت Bing"""
    try:
        q = urllib.parse.parse_qs(urllib.parse.urlparse(bing_link.replace("&amp;", "&")).query)
        real = q.get("url", [""])[0]
        if real.startswith("http"):
            return real
    except Exception:
        pass
    return bing_link


def from_bing_news() -> list[dict]:
    """اخبار تازهٔ حوزهٔ نظام مهندسی از خبرگزاری‌ها (وقتی خود سایت در دسترس نیست)"""
    xml = http_get(BING_FEED)
    if not xml or "<item" not in xml:
        return []
    items: list[dict] = []
    for block in re.findall(r"<item>[\s\S]*?</item>", xml)[:15]:
        title = re.search(r"<title>([\s\S]*?)</title>", block)
        link = re.search(r"<link>([\s\S]*?)</link>", block)
        pub = re.search(r"<pubDate>([\s\S]*?)</pubDate>", block)
        src = re.search(r"<News:Source>([\s\S]*?)</News:Source>", block)
        if not (title and link):
            continue
        t = clean_title(title.group(1))
        if len(t) < 12:
            continue
        items.append(
            {
                "title": t,
                "link": bing_real_url(link.group(1).strip()),
                "ts": parse_pubdate(pub.group(1) if pub else None),
                "src": (src.group(1).strip() if src else "منابع خبری"),
            }
        )
    print(f"[gen_news] bing news fallback: {len(items)} items")
    return items


def main() -> int:
    merged: list[dict] = []
    seen: set[str] = set()
    for strategy in (from_site_rss, from_homepage, from_google_news, from_bing_news):
        for it in strategy():
            key = it["link"].rstrip("/")
            if key in seen:
                continue
            seen.add(key)
            merged.append(it)
        # با اولین راهبردِ موفقِ درست‌نشان (inbr) بسكت؛ وگرنه با Bing ادامه بده تا ≥۸ تیتر جمع شود
        if merged and all(i.get("src") == "inbr.ir" for i in merged) and len(merged) >= 8:
            break
        if len(merged) >= 8:
            break
    # جدیدترین اول (بی‌تاریخ‌ها آخر) — حداکثر ۱۰ تیتر
    merged.sort(key=lambda x: x["ts"] or 0, reverse=True)
    merged = merged[:10]

    prev = {"items": []}
    if OUT.exists():
        try:
            prev = json.loads(OUT.read_text(encoding="utf-8"))
        except Exception:
            pass

    if not merged:
        if prev.get("items"):
            print("[gen_news] no fresh items — keeping existing db/news.json")
            return 0
        # هیچ منبعی در دسترس نبود و قبلی هم نیست — فایل با fallback خالی نمی‌سازیم
        print("[gen_news] no items at all — skip writing", file=sys.stderr)
        return 0

    payload = {
        "updatedAt": int(time.time() * 1000),
        "source": "inbr.ir",
        "items": merged,
    }
    # فقط اگر محتوا عوض شده بنویس — کامیت خالی نسازد
    old_sig = json.dumps([(i["title"], i["link"]) for i in prev.get("items", [])], ensure_ascii=False)
    new_sig = json.dumps([(i["title"], i["link"]) for i in merged], ensure_ascii=False)
    if old_sig == new_sig:
        print("[gen_news] unchanged — skip")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[gen_news] wrote db/news.json with {len(merged)} items ({datetime.now(timezone.utc).isoformat()})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
