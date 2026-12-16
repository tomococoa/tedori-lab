"""Send changed (or all) sitemap URLs of this GitHub Pages site to IndexNow.

Bing, Yandex, Seznam, Naver etc. share submissions made to api.indexnow.org.
Run by .github/workflows/indexnow.yml after every push to main.
Env: SITE_BASE (https://tomococoa.github.io/<repo>), SITE_DIR (folder Pages serves),
     INDEXNOW_KEY, MODE (all|changed), BEFORE, AFTER (commit shas for "changed").
"""
import json, os, re, subprocess, sys, time, urllib.request

BASE = os.environ["SITE_BASE"].rstrip("/")
SITE_DIR = os.environ.get("SITE_DIR", ".").strip("/") or "."
KEY = os.environ["INDEXNOW_KEY"]
MODE = os.environ.get("MODE", "changed")
KEY_URL = f"{BASE}/{KEY}.txt"
HOST = re.sub(r"^https?://", "", BASE).split("/")[0]


def sitemap_urls():
    path = os.path.join(SITE_DIR, "sitemap.xml")
    return re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", open(path, encoding="utf-8").read())


def file_to_url(f):
    prefix = "" if SITE_DIR == "." else SITE_DIR + "/"
    if not f.startswith(prefix) or not f.endswith(".html"):
        return None
    rel = f[len(prefix):]
    if rel == "index.html":
        return BASE + "/"
    if rel.endswith("/index.html"):
        return f"{BASE}/{rel[:-len('index.html')]}"
    return f"{BASE}/{rel}"


def changed_urls(all_urls):
    before, after = os.environ.get("BEFORE", ""), os.environ.get("AFTER", "HEAD")
    if not before or set(before) == {"0"}:
        return all_urls
    try:
        out = subprocess.check_output(["git", "diff", "--name-only", before, after], text=True)
    except subprocess.CalledProcessError:
        return all_urls
    files = out.split()
    if any(f.endswith(f"{KEY}.txt") for f in files):
        return all_urls  # first run after the key was added: send everything once
    wanted = {file_to_url(f) for f in files} - {None}
    return [u for u in all_urls if u in wanted]


def wait_for_key():
    for _ in range(30):
        try:
            with urllib.request.urlopen(KEY_URL + f"?t={int(time.time())}", timeout=20) as r:
                if r.read().decode().strip() == KEY:
                    return True
        except Exception as e:  # not deployed yet
            print("key not live yet:", e)
        time.sleep(30)
    return False


def main():
    urls = sitemap_urls()
    if MODE != "all":
        urls = changed_urls(urls)
    if not urls:
        print("no page changed; nothing to send")
        return 0
    if not wait_for_key():
        print("key file never became reachable:", KEY_URL)
        return 1
    time.sleep(60)  # let GitHub Pages finish publishing the changed pages
    body = json.dumps({"host": HOST, "key": KEY, "keyLocation": KEY_URL, "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            code = r.status
    except urllib.error.HTTPError as e:
        code = e.code
        print(e.read()[:300])
    print(f"IndexNow {code} for {len(urls)} URLs")
    for u in urls:
        print(" ", u)
    return 0 if code in (200, 202) else 1


if __name__ == "__main__":
    sys.exit(main())
