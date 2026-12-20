from setuptools import setup

package = 'ch14_adv_ops'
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
    description='CH14 advanced TF2 health check and resilient lookup lab, synthetic data only.',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={'console_scripts': [
        'tf_probe = ch14_adv_ops.tf_probe:main',
        'health_check = ch14_adv_ops.health_check:main',
        'resilient_lookup = ch14_adv_ops.resilient_lookup:main',
        'student_exercise = ch14_adv_ops.student_exercise:main',
    ]},
)
