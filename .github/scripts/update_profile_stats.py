"""Refresh the README's two layouts from public GitHub profile statistics."""
import json
import os
from pathlib import Path
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

OUTPUT = Path(__file__).resolve().parents[2] / "assets" / "profile"
ICONS = {
    "Total contributions": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v5m10-5v5M3 11h18"/>',
    "Current streak": '<path d="M12 2c1 5 5 6 4 11 2-1 3-3 3-5 5 6 3 14-6 14-7 0-11-6-8-12 0 3 2 4 3 4-1-5 2-8 4-12Z"/>',
    "Public repositories": '<path d="m12 2 10 5-10 5L2 7Zm-10 9 10 5 10-5M2 16l10 5 10-5"/>',
    "Focus area": '<circle cx="13" cy="12" r="9"/><circle cx="13" cy="12" r="5"/><circle cx="13" cy="12" r="1"/>',
}


def get_json(url, *, token=None):
    request = Request(url, headers={"User-Agent": "GitHub-profile-README"})
    if token:
        request.add_unredirected_header("Authorization", f"Bearer {token}")
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def count(value):
    if type(value) is not int or value < 0:
        raise ValueError(f"Unexpected statistic: {value!r}")
    return f"{value:,}"


def render(cards, columns):
    width, height, gap = 228, 146, 16
    canvas_width = columns * (width + gap) - gap
    canvas_height = (len(cards) // columns) * (height + gap) - gap
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{canvas_width}" height="{canvas_height}" '
             f'viewBox="0 0 {canvas_width} {canvas_height}" role="img" aria-labelledby="title desc">',
             '  <title id="title">GitHub at a glance</title>',
             '  <desc id="desc">' + ". ".join(f"{label}: {value}" for label, value, _ in cards) + '.</desc>',
             '  <defs><linearGradient id="card" x2="1" y2="1"><stop stop-color="#0d2038"/>'
             '<stop offset="1" stop-color="#061222"/></linearGradient></defs>',
             '  <g font-family="Segoe UI, Helvetica, Arial, sans-serif">']
    for index, (label, value, accent) in enumerate(cards):
        x = (index % columns) * (width + gap)
        y = (index // columns) * (height + gap)
        parts.extend([
            f'    <g transform="translate({x} {y})">',
            f'      <rect x="0.7" y="0.7" width="{width - 1.4}" height="{height - 1.4}" '
            'rx="11" fill="url(#card)" stroke="#276086" stroke-width="1.4"/>',
            f'      <g transform="translate(22 18) scale(1.48)" fill="none" stroke="{accent}" '
            f'stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">{ICONS[label]}</g>',
            f'      <text x="22" y="94" fill="#f3f8ff" font-size="33" font-weight="700">{value}</text>',
            f'      <text x="23" y="123" fill="#c1d3e6" font-size="18">{label}</text>',
            '    </g>',
        ])
    return "\n".join(parts + ["  </g>", "</svg>", ""])


def main():
    owner = os.environ.get("GITHUB_REPOSITORY_OWNER", "Ebadi1382")
    params = urlencode({"user": owner, "type": "json", "timezone": "Asia/Tehran"})
    stats = get_json(f"https://streak-stats.demolab.com/?{params}")
    profile = get_json(
        f"https://api.github.com/users/{quote(owner, safe='')}",
        token=os.environ.get("GH_TOKEN"),
    )
    cards = [
        ("Total contributions", count(stats["totalContributions"]), "#299dff"),
        ("Current streak", count(stats["currentStreak"]["length"]), "#ba93ff"),
        ("Public repositories", count(profile["public_repos"]), "#28d4ff"),
        ("Focus area", "Full-Stack", "#28d4ff"),
    ]
    for name, columns in [("stats.svg", 4), ("stats-compact.svg", 2)]:
        (OUTPUT / name).write_bytes(render(cards, columns).encode("utf-8"))


if __name__ == "__main__":
    main()
