from setuptools import setup, find_packages

setup(
    name='uPlot',
    version="0.1",
    packages=find_packages(),
    install_requires=['PyQt5', 'pyqtgraph', 'numpy'],
    tests_require=['pytest', 'pytest-qt'],
    dependency_links=[
        'https://github.com/timjolson/qt_utils.git'
    ]
)