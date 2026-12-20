from setuptools import setup
import glob
package = 'ch15_adv_launch'
setup(
    name=package, version='1.0.0', packages=[package],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/ch15_adv_launch']),
        ('share/ch15_adv_launch', ['package.xml']),
        ('share/ch15_adv_launch/launch', glob.glob('launch/*.launch.py')),
        ('share/ch15_adv_launch/config', glob.glob('config/*.yaml'))
    ],
    install_requires=['setuptools'], zip_safe=False,
    maintainer='CH15 Lab', maintainer_email='lab@example.org',
    description='Layered launch lab.', license='Apache-2.0', tests_require=['pytest'],
    entry_points={'console_scripts': [
        'worker_node = ch15_adv_launch.worker_node:main',
        'watchdog_node = ch15_adv_launch.watchdog_node:main',
        'student_exercise = ch15_adv_launch.student_exercise:main',
    ]},
)
