import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from xml.etree import ElementTree as ET
from lxml import html

root = Path(__file__).parent
urls = json.loads((root / "paths.json").read_text())
def fetch(item):
    key, url = item
    try:
        req = Request(url, headers={"User-Agent":"Profile-README-asset-verification"})
        with urlopen(req, timeout=32) as res:
            data = res.read()
            kind = res.headers.get_content_type()
            code = res.status
        if kind == "image/svg+xml":
            svg = ET.fromstring(data)
            assert svg.tag == "{http://www.w3.org/2000/svg}svg"
            (root/(key+".svg")).write_bytes(data)
            words = " ".join(" ".join(el.itertext()).strip() for el in svg.iter() if el.tag.rsplit("}",1)[-1] in ["text", "title", "desc"])
            print(key, code, kind, len(data), svg.get("viewBox"), " ".join(words.split())[:180], flush=True)
        else:
            print(key,code,kind,data[:95],flush=True)
    except HTTPError as e:
        print(key, e.code, e.read(95), flush=True)
    except (OSError,ValueError) as e:
        print(key,type(e).__name__,str(e)[:250],flush=True)

with ThreadPoolExecutor(max_workers=6) as pool:
    list(pool.map(fetch, urls.items()))
sample = '<p align="center"><picture><source media="(max-width: 700px)" srcset="'+urls["snake"]+'" width="480"><img src="'+urls["snake"]+'" width="48%" alt="test responsive widths"></picture> <picture><source media="(min-width: 701px)" srcset="'+urls["snake"]+' 1.3x"><img src="'+urls["snake"]+'" alt="test density"></picture></p>'
req=Request("https://api.github.com/markdown", method="POST",headers={"Content-Type":"application/json","User-Agent":"README-layout-check"},data=json.dumps({"text":sample, "mode":"gfm","context":"Ebadi1382/Ebadi1382"}).encode())
with urlopen(req,timeout=25) as resp:
    tree=html.fragment_fromstring(resp.read().decode(),create_parent="div")
print(html.tostring(tree, encoding='unicode')[:2500])

