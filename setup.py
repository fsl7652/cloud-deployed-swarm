from setuptools import setup
import os
from glob import glob

package_name = 'robot_fleet_bridge'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/config', ['config/config.yaml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Finn Stewart-Lewis',
    maintainer_email='finnstewartlewis@gmail.com',
    description='ROS2 to MQTT bridge for robot fleet management',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'bridge = robot_fleet_bridge.ros2_mqtt_bridge:main',
        ],
    },
)
EOF