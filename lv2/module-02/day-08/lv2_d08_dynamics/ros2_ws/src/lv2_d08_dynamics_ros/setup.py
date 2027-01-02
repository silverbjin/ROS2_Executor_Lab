from setuptools import setup
setup(name="lv2_d08_dynamics_ros", version="0.1.0", packages=["lv2_d08_dynamics_ros"],
      entry_points={"console_scripts": ["tracking_node = lv2_d08_dynamics_ros.tracking_node:main"]})
