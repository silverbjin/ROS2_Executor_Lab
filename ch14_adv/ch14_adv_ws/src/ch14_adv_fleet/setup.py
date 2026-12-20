from setuptools import setup

package = 'ch14_adv_fleet'
setup(
    name=package,
    version='1.0.0',
    packages=[package],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package]),
        ('share/' + package, ['package.xml']),
        ('share/' + package + '/launch', ['launch/fleet.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=False,
    maintainer='CH14 Lab',
    maintainer_email='lab@example.org',
    description='CH14 advanced TF2 multi-robot namespace, stamp offset and rosbag lab, synthetic data only.',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={'console_scripts': [
        'fleet_broadcaster = ch14_adv_fleet.fleet_broadcaster:main',
        'rotating_broadcaster = ch14_adv_fleet.rotating_broadcaster:main',
        'stamp_compare = ch14_adv_fleet.stamp_compare:main',
        'student_exercise = ch14_adv_fleet.student_exercise:main',
    ]},
)
