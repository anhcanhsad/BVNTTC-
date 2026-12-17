#!/usr/bin/env python3
"""Collect RSS items as editorial leads; never label them as false/disinformation."""
from __future__ import annotations
import email.utils
import html
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "feed.json"
FEEDS = [
    ("VnExpress", "https://vnexpress.net/rss/tin-moi-nhat.rss"),
    ("Tuổi Trẻ", "https://tuoitre.vn/rss/tin-moi-nhat.rss"),
    ("Thanh Niên", "https://thanhnien.vn/rss/home.rss"),
    ("Dân trí", "https://dantri.com.vn/rss/home.rss"),
    ("Google News · truy vấn tin giả", "https://news.google.com/rss/search?q=%22th%C3%B4ng+tin+sai+s%E1%BB%B1+th%E1%BA%ADt%22+OR+%22tin+gi%E1%BA%A3%22+OR+%22xuy%C3%AAn+t%E1%BA%A1c%22&hl=vi&gl=VN&ceid=VN:vi"),
    ("Google News · truy vấn mạng xã hội", "https://news.google.com/rss/search?q=%22m%E1%BA%A1ng+x%C3%A3+h%E1%BB%99i%22+%22xuy%C3%AAn+t%E1%BA%A1c%22+OR+%22th%C3%B4ng+tin+gi%E1%BA%A3%22&hl=vi&gl=VN&ceid=VN:vi"),
]
KEYWORDS = [
    "thông tin sai sự thật", "tin giả", "tin sai sự thật", "thông tin giả",
    "xuyên tạc", "bịa đặt", "thông tin sai lệch", "giả mạo",
    "lan truyền tin đồn", "tin đồn thất thiệt", "xử phạt vì đăng tải",
    "đăng tải thông tin", "mạo danh", "kích động", "bôi nhọ",
    "cắt ghép hình ảnh", "video giả", "deepfake", "tài khoản giả",
    "xúc phạm trên mạng", "lợi dụng mạng xã hội", "chống phá",
]
TOPIC_RULES = {
    "An ninh mạng": ["an ninh mạng", "tấn công mạng", "lừa đảo trực tuyến", "deepfake", "giả mạo", "tài khoản giả"],
    "Chính trị - chính sách": ["chính sách", "chính trị", "xuyên tạc", "chống phá", "quốc hội", "đảng", "nhà nước"],
    "Xã hội": ["xã hội", "cộng đồng", "người dân", "địa phương", "tin đồn"],
    "Giáo dục": ["giáo dục", "nhà trường", "học sinh", "sinh viên", "thi cử"],
    "Kinh tế": ["kinh tế", "ngân hàng", "chứng khoán", "giá vàng", "doanh nghiệp"],
}

def clean(value: str) -> str:
    value = html.unescape(re.sub(r"<[^>]+>", " ", value or ""))
    return re.sub(r"\s+", " ", value).strip()

def parse_date(value: str) -> str:
    if not value:
        return ""
    try:
        return email.utils.parsedate_to_datetime(value).astimezone(timezone.utc).isoformat()
    except Exception:
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc).isoformat()
        except Exception:
            return ""

def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()

def child_text(node, names):
    for child in list(node):
        if local_name(child.tag) in names:
            if local_name(child.tag) == "link" and child.attrib.get("href"):
                return child.attrib["href"]
            return "".join(child.itertext()).strip()
    return ""

def classify(text: str) -> str:
    t = text.lower()
    for topic, words in TOPIC_RULES.items():
        if any(w in t for w in words):
            return topic
    return "Khác"

def fetch(feed_name: str, url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "ToanCanhThongTin/1.0 (educational RSS reader)"})
    with urllib.request.urlopen(req, timeout=25) as response:
        raw = response.read()
    root = ET.fromstring(raw)
    items = [n for n in root.iter() if local_name(n.tag) in ("item", "entry")]
    out = []
    for item in items[:60]:
        title = clean(child_text(item, {"title"}))
        link = clean(child_text(item, {"link"}))
        summary = clean(child_text(item, {"description", "summary", "content"}))
        pub = child_text(item, {"pubdate", "published", "updated", "date"})
        blob = f"{title} {summary}".lower()
        if not title or not any(k in blob for k in KEYWORDS):
            continue
        # Google News often has publisher name in <source>; otherwise use feed name.
        publisher = child_text(item, {"source"}) or feed_name
        if link and link.startswith("/"):
            continue
        domain = urlparse(link).netloc.replace("www.", "") if link else ""
        source = publisher if publisher else domain
        out.append({
            "id": re.sub(r"[^a-z0-9]+", "-", (domain + "-" + title).lower()).strip("-")[:100],
            "title": title,
            "summary": summary[:520],
            "url": link,
            "published": parse_date(pub),
            "source": source,
            "topic": classify(blob),
            "platform": "Báo chí / nguồn công khai",
            "note": "Đầu mối tự động thu thập theo từ khóa; cần biên tập viên mở nguồn và thẩm định trước khi sử dụng.",
        })
    return out

def main():
    all_items = []
    errors = []
    for name, url in FEEDS:
        try:
            got = fetch(name, url)
            all_items.extend(got)
            print(f"OK {name}: {len(got)} mục phù hợp")
        except Exception as exc:
            errors.append({"source": name, "error": str(exc)[:250]})
            print(f"WARN {name}: {exc}")
    # Deduplicate by URL, then title if URL is missing; newest first.
    unique = {}
    for item in all_items:
        key = item["url"] or item["title"].lower()
        if key not in unique:
            unique[key] = item
    articles = sorted(unique.values(), key=lambda x: x.get("published") or "", reverse=True)[:100]
    payload = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "articles": articles,
        "sourceCount": len(FEEDS),
        "errors": errors,
        "editorialNotice": "RSS items are leads, not verified findings. No item is automatically classified as false or hostile."
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(articles)} items to {OUT}")

if __name__ == "__main__":
    main()
