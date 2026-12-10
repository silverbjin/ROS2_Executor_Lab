"""D10-only camera-rate candidate. Never alter installed model."""
import xml.etree.ElementTree as ET
from pathlib import Path

def make_model(source, destination, camera_hz=10):
    source=Path(source);destination=Path(destination)
    if source.resolve()==destination.resolve() or destination.exists():
        raise ValueError("destination must be a new copy")
    if camera_hz not in (5,10,30):raise ValueError("unsupported profile")
    root=ET.parse(source)
    camera=root.findall(".//sensor[@name='camera'][@type='camera']/update_rate")
    scan=root.findall(".//sensor[@name='hls_lfcd_lds'][@type='gpu_lidar']/update_rate")
    if len(camera)!=1 or len(scan)!=1 or float(camera[0].text)!=30 or float(scan[0].text)!=10:
        raise ValueError("unexpected upstream sensor configuration")
    camera[0].text=str(camera_hz)
    root.write(destination,encoding="utf-8",xml_declaration=True)
    return {"original_camera_hz":30,"camera_hz":camera_hz,"lidar_hz":10}
