"""Check the templates: valid XML, the same as each app's own copy, and every link and image version exists."""

import json
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).parent
OWN_COPY = {  # template -> the copy its app keeps
    "stevefax.xml": "https://raw.githubusercontent.com/seeburginrun/stevefax/main/deploy/stevefax.xml",
    "marklaniscan.xml": "https://raw.githubusercontent.com/seeburginrun/markLaniscan/main/deploy/marklaniscan.xml",
    "dungeons-on-rails.xml": "https://raw.githubusercontent.com/seeburginrun/dungeons-on-rails/main/deploy/dungeons-on-rails.xml",
}
NEEDED = ("Name", "Repository", "Registry", "Support", "Project", "Overview", "Category", "TemplateURL", "Icon")


def get(url, headers=None):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers or {}), timeout=30) as r:
        return r.read()


def same(xml):
    """The template without comments and layout, to compare two copies."""
    return ET.canonicalize(xml, strip_text=True)


def image_tags(image):
    name = image.removeprefix("ghcr.io/")
    token = json.loads(get(f"https://ghcr.io/token?scope=repository:{name}:pull"))["token"]
    return json.loads(get(f"https://ghcr.io/v2/{name}/tags/list?n=1000", {"Authorization": f"Bearer {token}"}))["tags"]


def problems(file):
    xml = file.read_text(encoding="utf-8")
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as e:
        yield f"isn't valid XML: {e}"
        return
    yield from (f"has no {tag}" for tag in NEEDED if not (root.findtext(tag) or "").strip())
    if not (root.findtext("TemplateURL") or "").endswith(f"/unraid-templates/main/{file.name}"):
        yield "has a TemplateURL that isn't this file"
    for c in root.iter("Config"):
        if not c.get("Name") or not c.get("Target") or c.get("Type") not in ("Port", "Path", "Variable", "Device", "Label"):
            yield f"has a Config without a name, target or known type: {c.attrib}"
        if re.search(r"password|token|key|secret", c.get("Target", ""), re.I) and c.get("Mask") != "true":
            yield f"shows {c.get('Name')} on screen: set Mask to true"
    if file.name not in OWN_COPY:
        yield "isn't in OWN_COPY in check.py"
    elif same(get(OWN_COPY[file.name]).decode()) != same(xml):
        yield f"differs from the app's own copy: {OWN_COPY[file.name]}"
    for tag in ("Icon", "Screenshot"):
        for e in root.iter(tag):
            try:
                picture = get(e.text.strip())
                if not (picture.startswith(b"\x89PNG") or tag == "Screenshot" and picture[8:12] == b"WEBP"):
                    yield f"has a {tag} in the wrong format: {e.text}"
            except (urllib.error.URLError, ValueError, AttributeError) as error:
                yield f"has a {tag} that doesn't load: {e.text} ({error})"
    image, _, default = (root.findtext("Repository") or "").partition(":")
    tags = image_tags(image)
    for tag in [default, *(b.findtext("Tag") for b in root.iter("Branch"))]:
        if tag not in tags:
            yield f"offers version {tag}, which has no image"


def main():
    bad = 0
    files = sorted(f for f in HERE.glob("*.xml") if f.name != "ca_profile.xml")
    ET.parse(HERE / "ca_profile.xml")
    for file in files:
        found = list(problems(file))
        bad += len(found)
        print(f"{file.name}: {'OK' if not found else ''}")
        print("".join(f"  {p}\n" for p in found), end="")
    return 1 if bad or not files else 0


if __name__ == "__main__":
    sys.exit(main())
