from setuptools import setup
setup(name='ch13_qos_lab', version='0.1.0', license='BSD-3-Clause', packages=['ch13_qos_lab'],
      data_files=[('share/ament_index/resource_index/packages', ['resource/ch13_qos_lab']),
                  ('share/ch13_qos_lab', ['package.xml'])],
      install_requires=['setuptools'], zip_safe=False,
      entry_points={'console_scripts': [
          'ch13_worker=ch13_qos_lab.worker:main',
          'ch13_graph=ch13_qos_lab.graph_probe:main']})
