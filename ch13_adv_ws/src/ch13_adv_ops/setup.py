from setuptools import setup

package = 'ch13_adv_ops'
setup(
    name=package,
    version='1.0.0',
    packages=[package],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/ch13_adv_ops']),
        ('share/ch13_adv_ops', ['package.xml']),
        ('share/ch13_adv_ops/config', ['config/bag_qos_override.yaml']),
        ('share/ch13_adv_ops/config', ['config/bag_qos_override_wrong.yaml']),
    ],
    install_requires=['setuptools'],
    zip_safe=False,
    maintainer='CH13 Lab',
    maintainer_email='lab@example.org',
    description='QoS event monitoring, rosbag QoS and topic review lab, synthetic data only.',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={'console_scripts': [
        'event_monitor = ch13_adv_ops.event_monitor:main',
        'review_check = ch13_adv_ops.review_check:main',
        'student_exercise = ch13_adv_ops.student_exercise:main',
    ]},
)
