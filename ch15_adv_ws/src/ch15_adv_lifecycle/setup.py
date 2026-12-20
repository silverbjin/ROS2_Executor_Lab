from setuptools import setup
import glob
package = 'ch15_adv_lifecycle'
setup(
    name=package, version='1.0.0', packages=[package],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/ch15_adv_lifecycle']),
        ('share/ch15_adv_lifecycle', ['package.xml']),
        ('share/ch15_adv_lifecycle/launch', glob.glob('launch/*.launch.py'))
    ],
    install_requires=['setuptools'], zip_safe=False,
    maintainer='CH15 Lab', maintainer_email='lab@example.org',
    description='Lifecycle manager bringup lab.', license='Apache-2.0', tests_require=['pytest'],
    entry_points={'console_scripts': [
        'managed_node = ch15_adv_lifecycle.managed_node:main',
        'lifecycle_manager = ch15_adv_lifecycle.manager:main',
        'student_exercise = ch15_adv_lifecycle.student_exercise:main',
    ]},
)
