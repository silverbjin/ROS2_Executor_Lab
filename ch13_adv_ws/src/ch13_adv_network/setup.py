from setuptools import setup

package = 'ch13_adv_network'
setup(
    name=package,
    version='1.0.0',
    packages=[package],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/ch13_adv_network']),
        ('share/ch13_adv_network', ['package.xml']),
        ('share/ch13_adv_network/config', ['config/fastdds_profile.xml']),
        ('share/ch13_adv_network/config', ['config/cyclonedds.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=False,
    maintainer='CH13 Lab',
    maintainer_email='lab@example.org',
    description='Loss/delay injection and RMW configuration lab, synthetic data only.',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={'console_scripts': [
        'loss_proxy = ch13_adv_network.loss_proxy:main',
        'rmw_probe = ch13_adv_network.rmw_probe:main',
        'rmw_check = ch13_adv_network.rmw_check:main',
        'student_exercise = ch13_adv_network.student_exercise:main',
    ]},
)
