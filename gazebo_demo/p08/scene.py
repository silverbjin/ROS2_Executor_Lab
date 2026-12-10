"""Generate independent P08 visual variant; no collision or pose edits."""
from pathlib import Path
from xml.etree import ElementTree as ET
def make_scene(src,dst):
    dst=Path(dst)
    if dst.exists() or Path(src).resolve()==dst.resolve():raise ValueError("new output required")
    t=ET.parse(src)
    for model in t.findall(".//world/model"):
        name=model.get("name")
        if name=="floor":color="0.86 0.89 0.92 1"
        elif name.startswith("table"):color="0.80 0.46 0.18 1"
        else:continue
        for material in model.findall(".//visual/material"):
            for k in ("ambient","diffuse"):
                e=material.find(k)
                if e is None:e=ET.SubElement(material,k)
                e.text=color
    t.write(dst,encoding="utf-8",xml_declaration=True)
