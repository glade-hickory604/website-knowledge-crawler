import json
import sys
import time
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup


def crawl(start_url, max_pages=10):
    domain = urlparse(start_url).netloc
    queue = [start_url]
    seen = set()
    pages = []
    while queue and len(pages) < max_pages:
        url = queue.pop(0)
        if url in seen:
            continue
        seen.add(url)
        try:
            resp = requests.get(url, timeout=10, headers={"User-Agent": "KnowledgeCrawler/1.0"})
            resp.raise_for_status()
        except requests.RequestException as exc:
            print(f"skip {url}: {exc}", file=sys.stderr)
            continue
        soup = BeautifulSoup(resp.text, "html.parser")
        title = soup.title.get_text(strip=True) if soup.title else url
        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()
        text = " ".join(soup.stripped_strings)
        pages.append({"url": url, "title": title, "text": text[:4000]})
        for link in soup.find_all("a", href=True):
            next_url = urljoin(url, link["href"]).split("#")[0]
            if urlparse(next_url).netloc == domain and next_url not in seen:
                queue.append(next_url)
        time.sleep(0.2)
    return pages


def main():
    start = sys.argv[1] if len(sys.argv) > 1 else "https://example.com"
    output = sys.argv[2] if len(sys.argv) > 2 else "knowledge.jsonl"
    pages = crawl(start)
    with open(output, "w", encoding="utf-8") as f:
        for page in pages:
            f.write(json.dumps(page, ensure_ascii=False) + "\n")
    print(f"saved {len(pages)} pages to {output}")


if __name__ == "__main__":
    main()