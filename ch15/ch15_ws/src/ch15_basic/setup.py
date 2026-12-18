from setuptools import setup
import os
from glob import glob
package_name = "ch15_basic"
setup(
    name=package_name, version="0.1.0",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.launch.py")),
        (os.path.join("share", package_name, "config"), glob("config/*.yaml")),
    ],
    install_requires=["setuptools"], zip_safe=True,
    maintainer="CH15 Instructor", maintainer_email="instructor@example.com",
    description="CH15 talker/listener/lifecycle demos", license="Apache-2.0",
    entry_points={"console_scripts": [
        "talker = ch15_basic.talker:main",
        "listener = ch15_basic.listener:main",
        "lifecycle_talker = ch15_basic.lifecycle_talker:main",
    ]},
)
