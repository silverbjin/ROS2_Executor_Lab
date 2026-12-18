from setuptools import setup

package = 'ch14_time'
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
    maintainer='CH14 Lab',
    maintainer_email='lab@example.org',
    description='CH14 ROS 2 Jazzy TF2 time lookup comparison lab, synthetic data only.',
    license='Apache-2.0',
    tests_require=['pytest'],
    # ros2 run의 실행 이름과 Python 진입점을 연결한다.
    entry_points={'console_scripts': [
        'time_compare = ch14_time.time_compare:main',
    ]},
)
