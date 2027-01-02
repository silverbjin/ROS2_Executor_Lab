from setuptools import setup
setup(name="lv2_d03_pid_ros", version="0.1.0", packages=["lv2_d03_pid_ros"],
      entry_points={"console_scripts": ["pid_node = lv2_d03_pid_ros.pid_node:main"]})
