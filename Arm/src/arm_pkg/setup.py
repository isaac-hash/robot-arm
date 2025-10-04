import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'arm_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*launch.py'))),
        # This copies all files from your local 'urdf' folder into the 'share/arm_pkg/urdf' location.
        (os.path.join('share', package_name, 'urdf'), glob(os.path.join('urdf', '*.*'))), 
        (os.path.join('share', package_name, 'config'), glob(os.path.join('config', '*.yaml'))), 
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='user',
    maintainer_email='user@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
        
                                'arm_pkg_node = arm_pkg.arm_pkg_node:main'
],
    },
)
