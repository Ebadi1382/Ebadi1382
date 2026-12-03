from pathlib import Path
from xml.etree import ElementTree as ET
import re
source=Path(__file__).parent
dest=Path("assets/profile/initial")
dest.mkdir(exist_ok=True)
for name in ("maze-light.svg","maze-dark.svg"):
    svg=(source/name).read_text(encoding="utf-8")
    root=ET.fromstring(svg)
    assert not any(n.tag.rsplit("}",1)[-1] in {"script","foreignObject"} for n in root.iter())
    assert all(v.startswith(("data:image/","#")) for n in root.iter() for k,v in n.attrib.items() if k.rsplit("}",1)[-1]=="href")
    width,height=root.get("width"),root.get("height")
    svg=svg.replace('<svg ',f'<svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="maze-title" ',1)
    svg=svg.replace('<desc>', '<title id="maze-title">Pac-Man on Ebadi1382’s GitHub contribution calendar</title><desc>Public contribution days through December 3, 2026. ',1)
    (dest/name).write_bytes((svg.rstrip()+"\n").encode())
    print(name,width,height)

