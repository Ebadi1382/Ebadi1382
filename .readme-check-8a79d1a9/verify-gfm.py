from concurrent.futures import ThreadPoolExecutor
from html import unescape
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from xml.etree import ElementTree as ET
import hashlib, json, re, subprocess
from lxml import html

root=Path.cwd()
qa=Path(__file__).parent
readme=(root/"README.md").read_text(encoding="utf-8")
def curl(url):
    p=subprocess.run(["curl.exe","--silent","--show-error","--fail","--location","--max-time","25","--retry","1","--user-agent","GitHub-Profile-README-check",url],capture_output=True,check=True)
    return p.stdout
req=Request("https://api.github.com/markdown",method="POST",headers={"User-Agent":"Profile-README-review","Content-Type":"application/json","Accept":"text/html"},data=json.dumps({"mode":"gfm","context":"Ebadi1382/Ebadi1382","text":readme}).encode())
with urlopen(req,timeout=30) as resp: markup=resp.read().decode()
(qa/"github.html").write_text(markup,encoding="utf-8")
tree=html.fragment_fromstring(markup,create_parent="article")
tree.set("class","markdown-body")
print("GFM headings:", [h.text_content().strip() for h in tree.xpath(".//h2")],flush=True)

def canonical(src):
    if urlparse(src).netloc=="camo.githubusercontent.com":
        return bytes.fromhex(urlparse(src).path.rsplit("/",1)[1]).decode()
    return src
nodes=tree.xpath(".//img|.//source")
remote={}
for el in nodes:
    attr = "srcset" if el.tag=="source" else "src"
    src=el.get(attr)
    assert src,el.attrib
    if el.tag=="img": assert "alt" in el.attrib
    orig=canonical(src)
    if orig.startswith("https://"):
        remote.setdefault(orig,set()).add(src)
def check(item):
    orig,links=item
    body=curl(orig)
    doc=ET.fromstring(body)
    assert doc.tag=="{http://www.w3.org/2000/svg}svg", orig
    text=" ".join(" ".join(n.itertext()) for n in doc.findall(".//{*}text"))
    assert not re.search("something went wrong|error fetching|deployment paused",text,re.I),orig
    if "img.shields.io" in orig: assert doc.get("aria-label") and doc.findall(".//{*}image"),orig
    if "streak-stats." in orig: assert "Current Streak" in text and "Longest Streak" in text
    if "github-stats-extended" in orig: assert "Alireza Ebadi" in text and "Total Stars Earned" in text
    if "trophy." in orig: assert "Repositories" in text and "Commits" in text
    if "workers.dev/graph" in orig: assert "Contributions" in text and "Days" in text
    if "visitor-badge" in orig: assert "Profile Views" in text and re.search(r"\d",text)
    if orig.endswith("/snake.svg"): assert b"@keyframes" in body
    for url in links-{orig}:
        try:
            proxy=curl(url)
            assert ET.fromstring(proxy).tag==doc.tag
        except Exception as e:
            print("GitHub image proxy failed for",orig,str(e)[:110],flush=True)
            raise
    local=qa/(hashlib.sha256(orig.encode()).hexdigest()[:16]+".svg")
    local.write_bytes(body)
    return orig,local
with ThreadPoolExecutor(max_workers=5) as pool:
    downloaded=dict(pool.map(check,remote.items()))
print("Verified",len(downloaded),"unique external SVGs;",sum(any(x!=u for x in srcs) for u,srcs in remote.items()),"through GitHub Camo, too.",flush=True)
for el in nodes:
    attr = "srcset" if el.tag=="source" else "src"
    src=canonical(el.get(attr))
    if src in downloaded:
        file=downloaded[src]
    else:
        assert src.startswith("assets/profile/"),src
        file=root/src
        ET.parse(file)
    el.set(attr,file.as_uri())
for theme in ["dark","light"]:
    css=curl(f"https://raw.githubusercontent.com/sindresorhus/github-markdown-css/main/github-markdown-{theme}.css")
    (qa/f"{theme}.css").write_bytes(css)
    bg="#0d1117" if theme=="dark" else "#fff"
    header=f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><link rel="stylesheet" href="{theme}.css"><style>body{{margin:0;background:{bg}}}.markdown-body{{box-sizing:border-box;max-width:1000px;margin:auto;padding:16px}}</style>'
    (qa/f"preview-{theme}.html").write_text(header+html.tostring(tree,encoding="unicode"),encoding="utf-8")
print("Layout previews ready.",flush=True)
