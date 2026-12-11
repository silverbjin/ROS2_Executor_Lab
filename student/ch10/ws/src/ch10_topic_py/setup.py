from setuptools import setup
name = 'ch10_topic_py'
setup(name=name, version='0.1.0', packages=[name],
      data_files=[('share/ament_index/resource_index/packages',['resource/'+name]),('share/'+name,['package.xml'])],
      install_requires=['setuptools'], zip_safe=True, maintainer='Ch10 maintainers',
      maintainer_email='maintainer@example.invalid', description='Isolated topic examples', license='Apache-2.0',
      entry_points={'console_scripts': [
          'velocity_publisher = ch10_topic_py.velocity_publisher:main',
          'velocity_subscriber = ch10_topic_py.velocity_subscriber:main',
          'sequence_publisher = ch10_topic_py.sequence_publisher:main',
          'sequence_subscriber = ch10_topic_py.sequence_subscriber:main']})
