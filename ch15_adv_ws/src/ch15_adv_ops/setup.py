from setuptools import setup
import glob
package = 'ch15_adv_ops'
setup(
    name=package, version='1.0.0', packages=[package],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/ch15_adv_ops']),
        ('share/ch15_adv_ops', ['package.xml']),
        ('share/ch15_adv_ops', ['package.xml'])
    ],
    install_requires=['setuptools'], zip_safe=False,
    maintainer='CH15 Lab', maintainer_email='lab@example.org',
    description='Ops lab.', license='Apache-2.0', tests_require=['pytest'],
    entry_points={'console_scripts': [
        'smoke_check = ch15_adv_ops.smoke_check:main',
        'deps_check = ch15_adv_ops.deps_check:main',
        'build_measure = ch15_adv_ops.build_measure:main',
        'diagnose = ch15_adv_ops.diagnose:main',
        'perf_check = ch15_adv_ops.perf_check:main',
        'student_exercise = ch15_adv_ops.student_exercise:main',
    ]},
)
