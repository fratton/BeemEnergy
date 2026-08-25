#!/usr/bin/env python3
"""Setup script for BeemEnergy Domoticz plugin."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="domoticz-beemenergy",
    version="1.2.0",
    author="fratton",
    author_email="",
    description="Beem Energy Plugin for Domoticz home automation",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/fratton/BeemEnergy",
    packages=find_packages(),
    py_modules=["plugin"],
    install_requires=["requests>=2.25.0"],
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Home Automation",
    ],
    python_requires=">=3.8",
    keywords=["domoticz", "plugin", "beem", "energy", "solar"],
    project_urls={
        "Bug Reports": "https://github.com/fratton/BeemEnergy/issues",
        "Source": "https://github.com/fratton/BeemEnergy",
    },
)
