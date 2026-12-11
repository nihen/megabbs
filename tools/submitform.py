import sys,urllib.request,urllib.parse
from html.parser import HTMLParser
B="http://100.105.241.112:8091/megabbs/"
class P(HTMLParser):
    def __init__(s): super().__init__(); s.f=[]; s.ta=None
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=="input" and a.get("name") and a.get("type","text").lower() not in("submit","reset"):
            if a.get("type","").lower()=="radio" and "checked" not in a: return
            s.f.append([a["name"],a.get("value","")])
        elif t=="textarea": s.ta=[a["name"],""]; s.f.append(s.ta)
        elif t=="select": s.f.append([a["name"],"+"])
    def handle_endtag(s,t):
        if t=="textarea": s.ta=None
    def handle_data(s,d):
        if s.ta is not None: s.ta[1]+=d
url=sys.argv[1]; ov=dict(x.split("=",1) for x in sys.argv[2:])
p=P(); p.feed(urllib.request.urlopen(B+url).read().decode("cp932","replace"))
d={k:v for k,v in p.f}; d.update(ov)
body=urllib.parse.urlencode({k:v.encode("cp932","replace") for k,v in d.items()}).encode()
r=urllib.request.urlopen(B+"kanri.cgi",body).read().decode("cp932","replace")
import re; print(re.sub(r"<[^>]+>","",r)[:600])
