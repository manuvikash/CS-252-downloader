#!/usr/bin/env python3

import os
import sys
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import urllib3
import threading

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "https://cs.sjsu.edu/~austin/cs252-spring26/"
LOCAL_ROOT = sys.argv[1] if len(sys.argv) > 1 else "cs252_files"

visited = set()

stats = {
    "downloaded": 0,
    "skipped": 0,
    "failed": 0,
    "total": 0
}

# ---------- Pretty Logging ----------

def color(text, code):
    return f"\033[{code}m{text}\033[0m"

def log_info(msg):
    print(color(msg, "36"))  # cyan

def log_success(msg):
    print(color(msg, "32"))  # green

def log_skip(msg):
    print(color(msg, "33"))  # yellow

def log_error(msg):
    print(color(msg, "31"))  # red

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def local_path(url):
    parsed = urlparse(url)
    rel = parsed.path.replace("/~austin/cs252-spring26/", "")
    return os.path.join(LOCAL_ROOT, rel)

# ---------- File Handling ----------

def download_file(url, response):
    path = local_path(url)
    ensure_dir(os.path.dirname(path))

    stats["total"] += 1

    if os.path.exists(path):
        local_size = os.path.getsize(path)
        remote_size = int(response.headers.get("Content-Length", 0))
        if remote_size and local_size == remote_size:
            stats["skipped"] += 1
            log_skip(f"SKIP      {path}")
            return

    try:
        with open(path, "wb") as f:
            f.write(response.content)
        stats["downloaded"] += 1
        log_success(f"DOWNLOADED {path}")
    except Exception as e:
        stats["failed"] += 1
        log_error(f"FAILED     {path} -> {e}")

# ---------- Crawl ----------

def crawl(url):
    if url in visited:
        return
    visited.add(url)

    try:
        response = requests.get(url, verify=False)
        response.raise_for_status()
    except Exception as e:
        stats["failed"] += 1
        log_error(f"Failed to fetch {url} -> {e}")
        return

    final_url = response.url

    if not final_url.startswith(BASE_URL):
        return

    content_type = response.headers.get("Content-Type", "")

    if "text/html" in content_type:
        soup = BeautifulSoup(response.text, "html.parser")

        if not final_url.endswith("/"):
            final_url += "/"

        ensure_dir(local_path(final_url))
        log_info(f"DIR       {final_url}")

        for a in soup.find_all("a"):
            href = a.get("href")
            if not href or href in ("../", "/"):
                continue

            next_url = urljoin(final_url, href)

            if next_url.startswith(BASE_URL):
                crawl(next_url)
    else:
        download_file(final_url, response)

# ---------- Main ----------

def main():
    print(color("\n===== CS252 Recursive Sync =====", "35"))
    print(color(f"Target URL : {BASE_URL}", "90"))
    print(color(f"Output Dir : {LOCAL_ROOT}\n", "90"))

    ensure_dir(LOCAL_ROOT)
    crawl(BASE_URL)

    # Summary
    print(color("\n========== SUMMARY ==========", "35"))
    print(color(f"Downloaded : {stats['downloaded']}", "32"))
    print(color(f"Skipped    : {stats['skipped']}", "33"))
    print(color(f"Failed     : {stats['failed']}", "31"))
    print(color(f"Processed  : {stats['total']}", "36"))
    print(color("================================\n", "35"))

if __name__ == "__main__":
    main()