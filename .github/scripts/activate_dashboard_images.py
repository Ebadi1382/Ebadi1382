"""Switch first-run README images to the repository's published workflow SVGs."""
import os
import re
from http.client import HTTPException
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree

PENDING_SOURCE = re.compile(
    r'\b(src|srcset)="[^"]+"\s+data-workflow-src="(https://raw\.githubusercontent\.com/[^"\s]+\.svg)"'
)
SVG = "{http://www.w3.org/2000/svg}"


def is_published(url):
    try:
        request = Request(url, headers={"User-Agent": "GitHub-profile-README"})
        with urlopen(request, timeout=12) as response:
            if response.headers.get_content_type() != "image/svg+xml":
                return False
            root = ElementTree.parse(response).getroot()
        shapes = {SVG + name for name in ("path", "rect", "circle", "use", "polyline")}
        if root.tag != SVG + "svg" or not any(node.tag in shapes for node in root.iter()):
            return False
        return not any(
            "something went wrong" in "".join(node.itertext()).lower() for node in root.iter(SVG + "text")
        )
    except (OSError, HTTPException, ElementTree.ParseError):
        return False


def activate(readme, repository):
    original = readme.read_bytes().decode("utf-8")
    prefix = f"https://raw.githubusercontent.com/{repository}/"
    targets = {target for _, target in PENDING_SOURCE.findall(original) if target.startswith(prefix)}
    published = {target for target in targets if is_published(target)}
    if not published:
        return

    def replace(match):
        attribute, target = match.groups()
        return f'{attribute}="{target}"' if target in published else match.group()

    updated = PENDING_SOURCE.sub(replace, original)
    readme.write_bytes(updated.encode("utf-8"))
    # Drop each bundled first-run maze only after its last README reference is promoted.
    for name in ("maze-light.svg", "maze-dark.svg"):
        relative = f"assets/profile/initial/{name}"
        if relative in original and relative not in updated:
            (readme.parent / relative).unlink(missing_ok=True)


if __name__ == "__main__":
    activate(Path(__file__).resolve().parents[2] / "README.md", os.environ["GITHUB_REPOSITORY"])
