from setuptools import setup

package = 'ch13_adv_discovery'
setup(
    name=package,
    version='1.0.0',
    packages=[package],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/ch13_adv_discovery']),
        ('share/ch13_adv_discovery', ['package.xml']),
        ('share/ch13_adv_discovery/launch', ['launch/domain_separation.launch.py']),
        ('share/ch13_adv_discovery/config', ['config/fastdds_client_profile.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=False,
    maintainer='CH13 Lab',
    maintainer_email='lab@example.org',
    description='Discovery server and domain separation lab, synthetic data only.',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={'console_scripts': [
        'discovery_check = ch13_adv_discovery.discovery_check:main',
        'node_pub = ch13_adv_discovery.node_pub:main',
        'node_sub = ch13_adv_discovery.node_sub:main',
        'student_exercise = ch13_adv_discovery.student_exercise:main',
    ]},
)
