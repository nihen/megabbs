#!/usr/bin/env python3
"""boardmenu.txt に載っている板のうち、まだ無いものを管理室（kanri.cgi）から作成する。

usage: create-boards.py BASE_URL KANRI_PASS BASIC_USER:BASIC_PASS [boardmenu.txt]
  例: create-boards.py https://megabbs.com 0000 admin:xxxx www/boardmenu.txt
"""
import base64, re, sys, urllib.error, urllib.parse, urllib.request
from html.parser import HTMLParser

base, kpass, basic = sys.argv[1].rstrip("/"), sys.argv[2], sys.argv[3]
menu = sys.argv[4] if len(sys.argv) > 4 else "www/boardmenu.txt"
auth = {"Authorization": "Basic " + base64.b64encode(basic.encode()).decode()}

def get(url, headers=None):
    return urllib.request.urlopen(urllib.request.Request(url, headers=headers or {})).read().decode("cp932", "replace")

class Form(HTMLParser):
    def __init__(s): super().__init__(); s.f = {}; s.ta = None
    def handle_starttag(s, t, a):
        a = dict(a); n = a.get("name"); ty = (a.get("type") or "text").lower()
        if t == "input" and n and ty not in ("submit", "reset"):
            if ty in ("radio", "checkbox") and "checked" not in a: return
            s.f[n] = a.get("value") or ""
        elif t == "textarea" and n: s.ta = n; s.f[n] = ""
        elif t == "select" and n: s.f[n] = "no"
    def handle_endtag(s, t):
        if t == "textarea": s.ta = None
    def handle_data(s, d):
        if s.ta: s.f[s.ta] += d

text = open(menu, "rb").read().decode("cp932")
boards = []
for bid, name in re.findall(r'href="https://(?:www\.)?megabbs\.com/(\w+)/index\.html"\s*>([^<]+)</a>', text):
    if bid not in [b for b, _ in boards]: boards.append((bid, name))

for bid, name in boards:
    try:
        urllib.request.urlopen(f"{base}/{bid}/index.html"); print("exists", bid); continue
    except urllib.error.HTTPError: pass
    p = Form(); p.feed(get(f"{base}/kanri.cgi?mode=itamake&pass={urllib.parse.quote(kpass)}", auth))
    p.f.update(board=bid, name=name, setumei=name, oekaki="no", nanashiita="no")
    body = urllib.parse.urlencode({k: v.encode("cp932", "replace") for k, v in p.f.items()}).encode()
    urllib.request.urlopen(urllib.request.Request(f"{base}/kanri.cgi", body, auth)).read()
    print("created", bid, name)
