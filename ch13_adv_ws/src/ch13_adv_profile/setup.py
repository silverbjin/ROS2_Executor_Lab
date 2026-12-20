from setuptools import setup

package = 'ch13_adv_profile'
setup(
    name=package,
    version='1.0.0',
    packages=[package],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/ch13_adv_profile']),
        ('share/ch13_adv_profile', ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=False,
    maintainer='CH13 Lab',
    maintainer_email='lab@example.org',
    description='Sensor stream QoS profile design lab, synthetic data only.',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={'console_scripts': [
        'stream_pub = ch13_adv_profile.stream_pub:main',
        'stream_sub = ch13_adv_profile.stream_sub:main',
        'profile_check = ch13_adv_profile.profile_check:main',
        'student_exercise = ch13_adv_profile.student_exercise:main',
    ]},
)
