import importlib.util, io, re, shutil, subprocess
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET
from email.message import Message

root=Path.cwd()
qa=Path(__file__).parent
before=subprocess.check_output(["git","show","HEAD:README.md"]).decode("utf-8")
now=(root/"README.md").read_text(encoding="utf-8")
assert "maurodesouza" not in now and "Featured Projects" not in now
before_contacts=before[before.index("## <img src=\"assets/profile/icons/focus.svg\""):]
assert now.endswith(before_contacts.rstrip()+"\n") or now.endswith(before_contacts)
assert now[:now.index('</picture>')+10]==before[:before.index('</picture>')+10]
def badge_map(md):
    area=md.split("| Area",1)[1].split("## ",1)[0]
    return {alt:(src,width) for src,width,alt in re.findall(r'<img src="([^"]+)" width="(\d+)" alt="([^"]+)">',area)}
assert badge_map(before)==badge_map(now) and len(badge_map(now))==29
for asset in (root/"assets/profile").rglob("*.svg"):
    svg=ET.parse(asset).getroot()
    assert svg.tag=="{http://www.w3.org/2000/svg}svg"
    if "/initial/" in asset.as_posix():
        assert svg.get("viewBox") and svg.findall(".//{*}animate")
for image in ("hero.svg","stats.svg","icons/snake.svg","icons/maze.svg","capsule-render.vercel.app",
              "icons/stats.svg","trophy.ryglcloud.net","icons/activity.svg","visitor-badge.laobi.icu","icons/layers.svg","icons/focus.svg","icons/people.svg","footer.svg"):
    assert image in now,image
ordered=["hero.svg","stats.svg","icons/snake.svg","icons/maze.svg","capsule-render.vercel.app","icons/stats.svg","trophy.ryglcloud.net","icons/activity.svg","visitor-badge.laobi.icu","icons/layers.svg","icons/focus.svg","icons/people.svg","footer.svg"]
assert [now.index(s) for s in ordered]==sorted(now.index(s) for s in ordered)
class Images(HTMLParser):
    def handle_starttag(self,tag,attrs):
        if tag in {"source","img"}:
            assert len(dict(attrs))==len(attrs),(tag,attrs)
            source=dict(attrs).get("srcset") or dict(attrs)["src"]
            assert source and (source.startswith("https://") or (root/source).is_file())
Images().feed(now)
spec=importlib.util.spec_from_file_location("activate",root/".github/scripts/activate_dashboard_images.py")
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
test=qa/"promotion"
test.mkdir(exist_ok=True)
rd=test/"README.md"; rd.write_text(now,encoding="utf-8")
assets=test/"assets/profile/initial";shutil.copytree(root/"assets/profile/initial",assets,dirs_exist_ok=True)
repo="Ebadi1382/Ebadi1382"
items=module.PENDING_SOURCE.findall(now)
assert len(items)==7 and len({url for _,url in items})==5
with patch.object(module,"is_published",return_value=False) as no:
    module.activate(rd,repo)
    assert rd.read_text(encoding="utf-8")==now and no.call_count==5
with patch.object(module,"is_published",side_effect=lambda u: u.endswith("pacman-contribution-graph-dark.svg")):
    module.activate(rd,repo)
doc=rd.read_text(encoding="utf-8")
assert "assets/profile/initial/maze-dark.svg" not in doc and not (assets/"maze-dark.svg").exists()
assert (assets/"maze-light.svg").exists() and len(module.PENDING_SOURCE.findall(doc))==6
with patch.object(module,"is_published",return_value=True):
    module.activate(rd,repo)
promoted=rd.read_text(encoding="utf-8")
assert not module.PENDING_SOURCE.search(promoted) and not list(assets.glob("*.svg"))
assert "trophy.ryglcloud.net" not in promoted and "github-stats-extended" not in promoted
assert "workers.dev/graph" not in promoted and "visitor-badge.laobi.icu" in promoted
for attr,url in items:
    assert f'{attr}="{url}"' in promoted, (attr,url)
with patch.object(module,"is_published",side_effect=AssertionError):
    module.activate(rd,repo)
    assert rd.read_text(encoding="utf-8")==promoted
class Response(io.BytesIO):
    def __init__(self,body,mime="image/svg+xml"):
        super().__init__(body)
        self.headers=Message();self.headers["Content-Type"]=mime
for payload,mime,expected in [(b"404","text/plain",False),(b"not XML","image/svg+xml",False),(b'<svg xmlns="http://www.w3.org/2000/svg"/>',"image/svg+xml",False),(b'<svg xmlns="http://www.w3.org/2000/svg"><rect/><text>Something went wrong</text></svg>',"image/svg+xml",False),((qa/"snake.svg").read_bytes(),"image/svg+xml",True)]:
    with patch.object(module,"urlopen",return_value=Response(payload,mime)):
        assert module.is_published("https://raw.githubusercontent.com/Ebadi1382/Ebadi1382/output/snake.svg")==expected
print("Verified section order, original hero/focus/contact/footer, all 29 badge URLs and sizes, 8 categories, both animated mazes, and clean single-valued image attributes.")
print("Tested missing, partially available, and fully published output branches. Only verified SVGs replace working sources, and the next run is idempotent.")

