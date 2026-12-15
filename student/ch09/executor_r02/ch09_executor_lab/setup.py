from setuptools import setup
name = 'ch09_executor_lab'
setup(name=name, version='0.1.0', packages=[name],
      data_files=[('share/ament_index/resource_index/packages', ['resource/'+name]),
                  ('share/'+name, ['package.xml', 'LICENSE'])],
      install_requires=['setuptools'], zip_safe=True,
      maintainer='CH09 educational project', maintainer_email='maintainer@example.invalid',
      description='Executor educational experiments', license='BSD-3-Clause',
      entry_points={'console_scripts': [
          'talker = ch09_executor_lab.talker:main',
          'observer = ch09_executor_lab.observer:main',
          'race = ch09_executor_lab.race:main',
          'server = ch09_executor_lab.service:server_main',
          'client = ch09_executor_lab.service:client_main',
      ]})
