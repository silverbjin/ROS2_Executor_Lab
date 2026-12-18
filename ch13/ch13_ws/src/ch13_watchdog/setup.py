from setuptools import setup

package = 'ch13_watchdog'
setup(
    name=package,
    version='1.0.0',
    packages=[package],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package]),
        ('share/' + package, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=False,
    maintainer='CH13 Lab',
    maintainer_email='lab@example.org',
    description='CH13 Jazzy synthetic data lab',
    license='Apache-2.0',
    tests_require=['pytest'],
    # ros2 run의 실행 이름과 Python 진입점을 연결한다.
    entry_points={'console_scripts': [
        'heartbeat_pub = ch13_watchdog.heartbeat_pub:main',
        'watchdog_sub = ch13_watchdog.watchdog_sub:main',
        'qos_design = ch13_watchdog.qos_design:main',
    ]},
)
