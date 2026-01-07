from setuptools import setup, find_packages

setup(
    name="chaff_model",
    version="0.1.0",
    description="A comprehensive chaff dispersion modeling system",
    author="Your Name",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    install_requires=[
        "numpy>=1.24.0",
        "scipy>=1.10.0",
        "matplotlib>=3.7.0",
    ],
    python_requires=">=3.8",
)
