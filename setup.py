import os
from setuptools import find_packages, setup

with open(os.path.join(os.path.dirname(__file__), 'README.md')) as readme:
    README = readme.read()

# allow setup.py to be run from any path
os.chdir(os.path.normpath(os.path.join(os.path.abspath(__file__), os.pardir)))

setup(
    name='django-svija',
    version='2.4.0',
    packages=find_packages(),
    include_package_data=True,
    package_data={
        'svija': [
            'locale/*/LC_MESSAGES/*.mo',
            'locale/*/LC_MESSAGES/*.po',
        ]
    },

#   package_data={'fixtures': ['svija/fixtures/*.json']},
    license='AGPL-3.0-or-later',
    description='A CMS for web sites built with Adobe Illustrator pages.',
    long_description=README,
    url='https://github.com/acswift/pwika-cloud',
    author='Andrew Swift',
    author_email='dev@acswift.com',
    classifiers=[
        'Environment :: Web Environment',
        'Framework :: Django',
        'Intended Audience :: Developers',
        'Operating System :: OS Independent',
        'Programming Language :: Python',
        'Programming Language :: Python :: 3',
        'Topic :: Internet :: WWW/HTTP',
        'Topic :: Internet :: WWW/HTTP :: Dynamic Content',
    ],
)
