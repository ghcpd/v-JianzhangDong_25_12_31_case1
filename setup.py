from setuptools import setup, find_packages

# Minimal packaging metadata; install_requires kept in sync with requirements.txt
setup(
    name="sample-chore-project",
    version="0.1.0",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[],
    python_requires=">=3.8",
)
