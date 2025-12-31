from setuptools import setup, find_packages


def _read_requirements(path: str = "requirements.txt") -> list[str]:
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return [ln.strip() for ln in fh if ln.strip() and not ln.strip().startswith("#")]
    except FileNotFoundError:
        return []


setup(
    name="sample-chore-project",
    version="0.1.0",
    packages=find_packages(),
    install_requires=_read_requirements(),
    python_requires=">=3.9",
)

