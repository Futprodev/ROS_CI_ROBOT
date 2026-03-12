from setuptools import find_packages, setup
from glob import glob

package_name = 'ci_agent_robot'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.py')),
        ('share/' + package_name + '/urdf',   glob('urdf/*')),
        ('share/' + package_name + '/worlds', glob('worlds/*')),
        ('share/' + package_name + '/config',   glob('config/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='maula',
    maintainer_email='maulanaammar101@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'patrol_node = ci_agent_robot.patrol_node:main',
            'telemetry_recorder = ci_agent_robot.telemetry_recorder:main',
        ],
    },
)


