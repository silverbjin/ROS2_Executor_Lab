from setuptools import find_packages, setup
package_name = "ch16_adv_observe"
setup(name=package_name, version="0.1.0", packages=find_packages(),
      data_files=[("share/ament_index/resource_index/packages", ["resource/" + package_name]),
                  ("share/" + package_name, ["package.xml"])],
      install_requires=["setuptools"], zip_safe=True,
      maintainer="CH16 Instructor", maintainer_email="instructor@example.com",
      description="CH16 advanced observe", license="Educational",
      entry_points={"console_scripts": [
          "signal_source = ch16_adv_observe.signal_source:main",
          "marker_array_pub = ch16_adv_observe.marker_array_pub:main",
          "noisy_node = ch16_adv_observe.noisy_node:main"]})
