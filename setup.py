from setuptools import setup, find_packages

with open("requirements.txt") as f:
    requirements = f.read().splitlines()

setup(
    name="behavior_guard",
    version="1.0.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "behavior-guard=main:main",
        ],
    },
    author="Your Name",
    author_email="your.email@example.com",
    description="Behavioral PC protection system",
    long_description=open("README.md").read() if open("README.md", "r").exists() else "",
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/behavior-guard",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: Microsoft :: Windows",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.11",
)
