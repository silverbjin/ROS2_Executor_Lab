from setuptools import setup
setup(name="lv2_d06_ik_ros", version="0.1.0", packages=["lv2_d06_ik_ros"],
      entry_points={"console_scripts": ["ik_node = lv2_d06_ik_ros.ik_node:main"]})
