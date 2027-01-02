from setuptools import setup
setup(name="lv2_d07_jacobian_ros", version="0.1.0", packages=["lv2_d07_jacobian_ros"],
      entry_points={"console_scripts": ["monitor_node = lv2_d07_jacobian_ros.monitor_node:main"]})
