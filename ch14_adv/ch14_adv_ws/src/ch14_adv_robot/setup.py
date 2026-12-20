from setuptools import setup

package = 'ch14_adv_robot'
setup(
    name=package,
    version='1.0.0',
    packages=[package],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package]),
        ('share/' + package, ['package.xml']),
        ('share/' + package + '/urdf', ['urdf/adv_robot.urdf', 'urdf/adv_robot_axis_violation.urdf']),
        ('share/' + package + '/launch', ['launch/robot.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=False,
    maintainer='CH14 Lab',
    maintainer_email='lab@example.org',
    description='CH14 advanced TF2 URDF and REP-105/103 standard check lab, synthetic data only.',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={'console_scripts': [
        'standard_check = ch14_adv_robot.standard_check:main',
        'joint_state_pub = ch14_adv_robot.joint_state_pub:main',
        'student_exercise = ch14_adv_robot.student_exercise:main',
    ]},
)
