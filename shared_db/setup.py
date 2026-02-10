# setup.py
from setuptools import setup, find_packages

setup(
    name="shared_database",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[],
    author="Biju Nair",
    description="Shared database access for multiple applications",
    python_requires=">=3.8",
)