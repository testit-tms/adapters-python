from setuptools import find_packages, setup

VERSION = "5.1.18.post600"

setup(
    name='testit-adapter-appium',
    version=VERSION,
    description='Appium companion adapter for Test IT',
    long_description=open('README.md', "r", encoding='utf-8').read(),
    long_description_content_type="text/markdown",
    url='https://github.com/testit-tms/adapters-python/',
    author='Integration team',
    author_email='integrations@testit.software',
    license='Apache-2.0',
    classifiers=[
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
    ],
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    install_requires=['testit-python-commons==' + VERSION],
    extras_require={
        'appium': ['Appium-Python-Client'],
        'pytest': ['pytest'],
    },
    entry_points={
        # Loaded only when pytest is installed; core AppiumListener needs no pytest.
        'pytest11': ['testit_adapter_appium = testit_adapter_appium.plugin']
    },
)
