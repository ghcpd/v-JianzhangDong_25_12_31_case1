from setuptools import setup, find_packages

setup(
    name="sample-chore-project",
    version="0.1.0",
    author="Sample Author",
    description="A sample project for chore issues demonstration",
    packages=find_packages(),
    install_requires=[
        "requests>=2.0",
        "numpy>=1.0",
    ],
)
