"""
Setup script for WoW Fishing Model
Modified by Aoife Hughes
"""

from setuptools import setup, find_packages
import os

# Read the contents of README file
this_directory = os.path.abspath(os.path.dirname(__file__))
with open(os.path.join(this_directory, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='wow-fishing-model',
    version='1.1.0',
    author='Aoife Hughes',
    description='A fishing bot for World of Warcraft Classic using image recognition',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/AoifeHughes/WoW-Fishing-Model',
    packages=find_packages(),
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: End Users/Desktop',
        'License :: OSI Approved :: GNU General Public License v3 or later (GPLv3+)',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
    ],
    python_requires='>=3.8',
    install_requires=[
        'pyautogui>=0.9.50',
        'opencv-python>=4.5.0',
        'pynput>=1.7.0',
        'soundcard>=0.4.2',
        'numpy>=1.20.0',
    ],
    entry_points={
        'console_scripts': [
            'wow-fishing-bot=wow_fishing_model:main',
        ],
    },
    include_package_data=True,
    keywords='wow world-of-warcraft fishing bot automation',
    project_urls={
        'Source': 'https://github.com/AoifeHughes/WoW-Fishing-Model',
        'Bug Reports': 'https://github.com/AoifeHughes/WoW-Fishing-Model/issues',
    },
)
