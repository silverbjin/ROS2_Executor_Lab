from setuptools import setup

package = 'ch14_adv_calib'
setup(
    name=package,
    version='1.0.0',
    packages=[package],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package]),
        ('share/' + package, ['package.xml']),
        ('share/' + package + '/launch', ['launch/calib.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=False,
    maintainer='CH14 Lab',
    maintainer_email='lab@example.org',
    description='CH14 advanced TF2 extrinsic error injection and correction lab, synthetic data only.',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={'console_scripts': [
        'extrinsic_broadcaster = ch14_adv_calib.extrinsic_broadcaster:main',
        'student_exercise = ch14_adv_calib.student_exercise:main',
    ]},
)
