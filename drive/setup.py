from setuptools import find_packages, setup

package_name = 'drive'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Harsh Kansara',
    maintainer_email='harsh@example.com',
    description='Publishes velocity commands to the rover drive system.',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'drive_node = drive.drive_node:main',
        ],
    },
)
