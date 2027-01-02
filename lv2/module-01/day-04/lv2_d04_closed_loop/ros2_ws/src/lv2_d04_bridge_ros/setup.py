from setuptools import setup
setup(name="lv2_d04_bridge_ros", version="0.1.0", packages=["lv2_d04_bridge_ros"],
      entry_points={"console_scripts": ["bridge_node = lv2_d04_bridge_ros.bridge_node:main"]})
