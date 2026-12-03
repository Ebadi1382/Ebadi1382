import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError,URLError
from xml.etree import ElementTree as ET
root=Path(__file__).parent
def probe(item):
    key,url=item
    try:
        with urlopen(Request(url,headers={"User-Agent":"Profile-README-check"}),timeout=23) as r:
            data=r.read()
            kind=r.headers.get_content_type()
            if kind!="image/svg+xml": print(key,kind);return
            svg=ET.fromstring(data)
            words=" ".join(" ".join(el.itertext()).strip() for el in svg.iter() if el.tag.rsplit("}",1)[-1] in {"text","title","desc"})
            print(key,r.status,svg.attrib.get("viewBox")," ".join(words.split())[:300])
            (root/(key+".svg")).write_bytes(data)
    except (OSError,ValueError) as e:
        print(key,repr(e))
with ThreadPoolExecutor(4) as pool:
    list(pool.map(probe,json.loads((root/"current-generators.json").read_text()).items()))
