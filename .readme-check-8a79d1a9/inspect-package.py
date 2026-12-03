from pathlib import Path
import base64,hashlib,tarfile,re
root=Path(__file__).parent
tarball=root/'maze-package.tgz'
assert base64.b64encode(hashlib.sha512(tarball.read_bytes()).digest()).decode()=='PINwu5uEapsX2yREDLUtuGgMGUH/wEqmvignLqcwHBEIcU23ViFI4/3U4nU3V1DQvNsn6kbfHDn++YWQxIod2Q=='
with tarfile.open(tarball) as tar:
    print(tar.getnames())
    js=tar.extractfile("package/dist/pacman-contribution-graph.min.js").read()
    (root/"maze-generator.cjs").write_bytes(js)
    print(tar.extractfile("package/cli/cli.js").read().decode()[:5500])
    data=js.decode()
    for pat in [r'https?://[^\x22\x27\x60\s{}]+',r'.{0,80}accessToken.{0,185}',r'.{0,80}contributionCalendar.{0,110}']:
        print(' '.join(sorted(set(re.findall(pat,data))))[:3800])
