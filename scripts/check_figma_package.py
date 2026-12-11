"""Check offline package structure, embedded assets and SVG validity."""

from pathlib import Path
from xml.etree import ElementTree
import base64
import json
import re
import zipfile
from io import BytesIO
from PIL import Image

root = Path(__file__).resolve().parent.parent
out = root / "artifacts/frame-figma/figma_export"
screens = json.loads((out / "screens.json").read_text(encoding="utf-8"))
assets = json.loads((out / "assets.json").read_text(encoding="utf-8"))
assert len(screens) == 10
assert len({(s["slug"], s["viewport"]) for s in screens}) == 10
assert len([s for s in screens if s["viewport"] == "desktop"]) == 10
assert len([s for s in screens if s["viewport"] == "mobile"]) == 0
for screen in screens:
    svg = ElementTree.parse(out / screen["file"]).getroot()
    assert int(svg.attrib["width"]) == screen["width"]
    assert int(svg.attrib["height"]) == screen["height"]
    for img in svg.findall("{http://www.w3.org/2000/svg}image"):
        assert img.attrib["{http://www.w3.org/1999/xlink}href"].startswith(
            "data:image/jpeg;base64,"
        )
for asset in assets.values():
    raw = base64.b64decode(asset["data"].split(",")[1], validate=True)
    image = Image.open(BytesIO(raw))
    image.verify()
ui = (out / "editable-importer/ui.html").read_text(encoding="utf-8")
payload = json.loads(re.search(r"const data=(.*?);\nconst button=", ui, re.S).group(1))
assert payload["screens"] == screens
assert payload["assets"] == assets
manifest = json.loads(
    (out / "editable-importer/manifest.json").read_text(encoding="utf-8")
)
assert manifest["networkAccess"]["allowedDomains"] == ["none"]
code = (out / "editable-importer/code.js").read_text(encoding="utf-8")
assert "fetch(" not in code
archive = root / "artifacts/Frame_Figma_Editable.zip"
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert len([n for n in z.namelist() if n.endswith(".svg")]) == 10
    assert not any("coffee" in n.lower() or "-mobile.svg" in n for n in z.namelist())
print(
    "PASS: 10 valid SVGs; embedded artwork decodes; UI matches JSON; offline manifest; clean ZIP CRC."
)
