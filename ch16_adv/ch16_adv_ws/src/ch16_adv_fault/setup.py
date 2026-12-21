from setuptools import find_packages, setup
package_name = "ch16_adv_fault"
setup(name=package_name, version="0.1.0", packages=find_packages(),
      data_files=[("share/ament_index/resource_index/packages", ["resource/" + package_name]),
                  ("share/" + package_name, ["package.xml"])],
      install_requires=["setuptools"], zip_safe=True,
      maintainer="CH16 Instructor", maintainer_email="instructor@example.com",
      description="CH16 advanced fault", license="Educational",
      entry_points={"console_scripts": [
          "fault_injector = ch16_adv_fault.fault_injector:main",
          "watchdog = ch16_adv_fault.watchdog:main"]})
