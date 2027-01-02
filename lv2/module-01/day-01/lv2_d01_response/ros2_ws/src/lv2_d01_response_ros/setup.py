from glob import glob

from setuptools import find_packages, setup


package_name = "lv2_d01_response_ros"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["tests"]),
    data_files=[
        ("share/ament_index/resource_index/packages", [f"resource/{package_name}"]),
        (f"share/{package_name}", ["package.xml"]),
        (f"share/{package_name}/launch", glob("launch/*.launch.py")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Jinho Bae",
    maintainer_email="silverbjin@gmail.com",
    description="LV2-D01 response and stability ROS 2 experiment.",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "reference_generator = lv2_d01_response_ros.reference_generator:main",
            "plant_simulator = lv2_d01_response_ros.plant_simulator:main",
            "p_controller = lv2_d01_response_ros.p_controller:main",
            "disturbance_injector = lv2_d01_response_ros.disturbance_injector:main",
            "metrics_logger = lv2_d01_response_ros.metrics_logger:main",
        ],
    },
)
