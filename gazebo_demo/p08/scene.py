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

def reduce_camera_resolution(model):
    """P08 candidate only; preserve camera frequency, sensor pose and collision geometry."""
    model=Path(model);t=ET.parse(model)
    nodes=t.findall(".//sensor[@name='camera'][@type='camera']/camera/image")
    if len(nodes)!=1:raise ValueError("unexpected camera image schema")
    n=nodes[0]
    if (n.findtext("width"),n.findtext("height"))!=("640","480"):
        raise ValueError("unexpected camera resolution")
    n.find("width").text="320";n.find("height").text="240"
    t.write(model,encoding="utf-8",xml_declaration=True)

def configure_lidar_rate(model, hz):
    """P08-only measured profile candidate; do not change installed model."""
    if hz not in (10,20):raise ValueError("unsupported P08 lidar profile")
    model=Path(model);t=ET.parse(model)
    nodes=t.findall(".//sensor[@name='hls_lfcd_lds'][@type='gpu_lidar']/update_rate")
    if len(nodes)!=1 or nodes[0].text!="10":raise ValueError("unexpected lidar schema")
    nodes[0].text=str(hz)
    t.write(model,encoding="utf-8",xml_declaration=True)


def configure_physics_step(world, step_ms):
    """Isolated P08 timing candidate; preserve collisions and sensor configuration."""
    if step_ms not in (1,2):raise ValueError("unsupported physics step")
    world=Path(world);t=ET.parse(world)
    e=t.find(".//world/physics/max_step_size")
    if e is None or float(e.text)!=.001:raise ValueError("unexpected physics baseline")
    e.text=str(step_ms/1000)
    t.write(world,encoding="utf-8",xml_declaration=True)


def lightweight_visual_model(model,world):
    """P08 visual-only profile, embed at HOME before GUI discovery."""
    import copy
    model=Path(model);world=Path(world);t=ET.parse(model)
    root=t.getroot().find("model");changed=[]
    for link in root.findall("link"):
        for visual in link.findall("visual"):
            if visual.find("geometry/mesh") is None:continue
            collision=link.find("collision")
            if collision is None or collision.find("geometry") is None:raise ValueError("visual without known collision shape")
            visual.remove(visual.find("geometry"));visual.append(copy.deepcopy(collision.find("geometry")))
            old=visual.find("pose")
            if old is not None:visual.remove(old)
            pose=collision.find("pose")
            if pose is not None:visual.insert(0,copy.deepcopy(pose))
            if link.get("name")=="base_link":
                mat=visual.find("material")
                for key in ("ambient","diffuse"):
                    item=mat.find(key)
                    if item is None:item=ET.SubElement(mat,key)
                    item.text="0.08 0.55 0.62 1"
            changed.append(link.get("name"))
    if set(changed)!={"base_link","base_scan","wheel_left_link","wheel_right_link"}:raise ValueError("unexpected mesh set")
    root.set("name","waffle_pi");root.find("pose").text="-1.65 0 0.01 0 0 0"
    t.write(model,encoding="utf-8",xml_declaration=True)
    w=ET.parse(world);w.getroot().find("world").append(copy.deepcopy(root));w.write(world,encoding="utf-8",xml_declaration=True)
    return changed
