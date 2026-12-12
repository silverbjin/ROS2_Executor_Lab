from setuptools import setup
package_name = 'ch11_comm_py'
setup(name=package_name, version='0.1.0', packages=[package_name],
      data_files=[('share/ament_index/resource_index/packages', ['resource/' + package_name]),
                  ('share/' + package_name, ['package.xml'])],
      install_requires=['setuptools'], zip_safe=True,
      maintainer='Ch11 course maintainer', maintainer_email='maintainer@example.invalid',
      description='Isolated communication education lab', license='BSD-3-Clause',
      entry_points={'console_scripts': [
          'add_server = ch11_comm_py.add_server:main',
          'add_client = ch11_comm_py.add_client:main',
          'control_node = ch11_comm_py.control_node:main']})
