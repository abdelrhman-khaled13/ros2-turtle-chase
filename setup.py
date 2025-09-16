from setuptools import setup
import os
from glob import glob

package_name = 'turtle_pkg'

data_files = [
    ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
    (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
]

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=data_files,
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Abdelrhman',
    maintainer_email='you@example.com',
    description='Turtle chase game for turtlesim (ROS2)',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'turtle_chase = turtle_pkg.turtle_chase:main',
        ],
    },
)