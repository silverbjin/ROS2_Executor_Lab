from setuptools import setup
import os
from glob import glob
package_name = "ch16_basic"
setup(
    name=package_name, version="0.1.0",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.launch.py")),
        (os.path.join("share", package_name, "config"), glob("config/*.rviz")),
    ],
    install_requires=["setuptools"], zip_safe=True,
    maintainer="CH16 Instructor", maintainer_email="instructor@example.com",
    description="CH16 debugging and testing demos", license="Apache-2.0",
    entry_points={"console_scripts": [
        "signal_publisher = ch16_basic.signal_publisher:main",
        "listener = ch16_basic.listener:main",
        "marker_publisher = ch16_basic.marker_publisher:main",
        "fault_node = ch16_basic.fault_node:main",
    ]},
)
