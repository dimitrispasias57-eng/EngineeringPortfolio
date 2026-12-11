"""Refresh browser assets from the four public source checkouts and verify their provenance."""

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
for name in ("thermo", "copilot", "hub", "pipe"):
    parser.add_argument("--" + name, type=Path, required=True)
args = parser.parse_args()
sources = vars(args)
for name, path in sources.items():
    if subprocess.check_output(["git", "-C", path, "status", "--porcelain"]):
        raise ValueError(f"{name} must be a clean checkout before packaging.")
pins = {
    name: subprocess.check_output(
        ["git", "-C", path, "rev-parse", "HEAD"], text=True
    ).strip()
    for name, path in sources.items()
}
if pins["pipe"] != "b95e52530df0f3d00df43bb0e134027cfa3948bf":
    raise ValueError("The pipeline source must match the reviewed Hub dependency.")


def committed_bytes(file):
    for name, checkout in sources.items():
        if file.is_relative_to(checkout):
            key = file.relative_to(checkout).as_posix()
            return subprocess.check_output(
                ["git", "-C", checkout, "show", pins[name] + ":" + key]
            )
    raise ValueError(f"No source checkout for {file.name}")


files = {}


def add_tree(path, target, patterns):
    for pattern in patterns:
        for file in sorted(path.glob(pattern)):
            files[target + file.relative_to(path).as_posix()] = committed_bytes(file)


thermo = args.thermo / "src/thermoai"
add_tree(thermo, "thermoai/", ["*.py", "artifacts/*.json"])
files.pop("thermoai/api.py")
add_tree(args.hub / "hub", "hub/", ["*.py", "adapters/*.py", "data/*"])
for name in ["app", "pipe_worker"]:
    files.pop("hub/" + name + ".py")
add_tree(args.copilot, "", ["copilot.py", "energy.py", "notes/*.md"])
pipe = args.pipe / "vendor/h2pipebench"
add_tree(pipe / "src/h2pipebench", "h2pipebench/", ["*.py", "_core/*.py"])
for name, path in sources.items():
    files["licenses/" + name + ".txt"] = committed_bytes(
        pipe / "LICENSE.txt" if name == "pipe" else path / "LICENSE"
    )
with ZipFile(ROOT / "runtime.zip", "w") as archive:
    for name, content in sorted(files.items()):
        archive.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)
p = ROOT / "thermo"
p.mkdir(exist_ok=True)
assets = thermo / "assets"
shutil.copyfile(assets / "style.css", p / "style.css")
html = (assets / "index.html").read_text(encoding="utf-8").replace("/assets/", "./")
html = html.replace('href="/guide"', 'href="guide.html"').replace(
    'href="/docs"',
    'href="https://github.com/dimitrispasias57-eng/ThermoAI#api-examples"',
)
html = html.replace(
    'src="./app.js"', 'src="../client.js"></script><script defer src="./app.js"'
)
html = html.replace("Local simulation", "Browser simulation").replace(
    "Loading local experiment", "Loading browser experiment"
)
html = html.replace("User guide</a>", 'User guide</a><a href="../">Portfolio</a>')
html = html.replace(
    '<div id="status"',
    '<button type="button" class="secondary" id="export" disabled>Download simulation JSON</button><div id="status"',
)
(p / "index.html").write_text(html, encoding="utf-8")
script = (assets / "app.js").read_text(encoding="utf-8")
a, b = script.index("async function request("), script.index("function rows(")
script = (
    script[:a]
    + """async function request(path, payload) {
  return browserCompute("thermal/" + path, payload || {});
}
"""
    + script[b:]
)
script = script.replace(
    "episode = e;",
    """episode = e;
    byId("export").disabled = false;
    byId("export").onclick = () => saveReport("thermoai-simulation.json", JSON.stringify({episode: e, strategies: c}, null, 2));""",
)
(p / "app.js").write_text(script, encoding="utf-8")
guide = (
    (assets / "guide.html")
    .read_text(encoding="utf-8")
    .replace("/assets/", "./")
    .replace('href="/"', 'href="./"')
)
md = MarkdownIt("commonmark", {"html": False}).enable("table")
(p / "guide.html").write_text(
    guide.replace(
        "<!-- guide -->",
        md.render((assets / "user-guide.md").read_text(encoding="utf-8")),
    ),
    encoding="utf-8",
)
for name in ("energy.md", "heat-removal.md"):
    (ROOT / "notes").mkdir(exist_ok=True)
    shutil.copyfile(args.copilot / "notes" / name, ROOT / "notes" / name)
manifest = {
    "commits": pins,
    "sha256": hashlib.sha256((ROOT / "runtime.zip").read_bytes()).hexdigest(),
}
(ROOT / "runtime.json").write_text(json.dumps(manifest, indent=2) + "\n")
